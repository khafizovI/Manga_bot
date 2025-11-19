from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import ADMINS, BACKEND_URL
import httpx
import os

router = Router()


class AdminStates(StatesGroup):
    waiting_for_manga_title = State()
    waiting_for_manga_cover = State()
    waiting_for_manga_description = State()
    waiting_for_chapter_manga_id = State()
    waiting_for_chapter_number = State()
    waiting_for_chapter_pdf = State()


def admin_keyboard():
    """Admin panel keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Добавить тайтл")],
            [KeyboardButton(text="📤 Загрузить главу")],
            [KeyboardButton(text="📋 Список жалоб")],
            [KeyboardButton(text="❌ Закрыть админ-панель")]
        ],
        resize_keyboard=True
    )
    return keyboard


def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id in ADMINS


@router.message(Command("admin"))
async def admin_panel(message: Message):
    """Show admin panel"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет доступа к админ-панели.")
        return
    
    await message.answer(
        "🔧 <b>Админ-панель</b>\n\n"
        "Выберите действие:",
        reply_markup=admin_keyboard()
    )


@router.message(F.text == "❌ Закрыть админ-панель")
async def close_admin_panel(message: Message, state: FSMContext):
    """Close admin panel"""
    if not is_admin(message.from_user.id):
        return
    
    await state.clear()
    await message.answer(
        "Админ-панель закрыта.",
        reply_markup=ReplyKeyboardRemove()
    )


# Add Manga Title Flow
@router.message(F.text == "➕ Добавить тайтл")
async def add_manga_start(message: Message, state: FSMContext):
    """Start adding manga"""
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "📝 Введите название манги:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(AdminStates.waiting_for_manga_title)


@router.message(AdminStates.waiting_for_manga_title)
async def process_manga_title(message: Message, state: FSMContext):
    """Process manga title"""
    await state.update_data(title=message.text)
    await message.answer("📸 Отправьте ссылку на обложку (URL):")
    await state.set_state(AdminStates.waiting_for_manga_cover)


@router.message(AdminStates.waiting_for_manga_cover)
async def process_manga_cover(message: Message, state: FSMContext):
    """Process manga cover URL"""
    await state.update_data(cover_url=message.text)
    await message.answer("📄 Введите описание манги:")
    await state.set_state(AdminStates.waiting_for_manga_description)


@router.message(AdminStates.waiting_for_manga_description)
async def process_manga_description(message: Message, state: FSMContext):
    """Process manga description and create manga"""
    data = await state.get_data()
    
    # Call backend API to create manga
    async with httpx.AsyncClient() as client:
        try:
            # Note: You need to create this endpoint in backend
            response = await client.post(
                f"{BACKEND_URL}/admin/manga/create",
                json={
                    "title": data["title"],
                    "cover_url": data["cover_url"],
                    "description": message.text
                }
            )
            
            if response.status_code == 200:
                manga_data = response.json()
                await message.answer(
                    f"✅ Манга успешно добавлена!\n\n"
                    f"ID: {manga_data.get('id')}\n"
                    f"Название: {data['title']}",
                    reply_markup=admin_keyboard()
                )
            else:
                await message.answer(
                    "❌ Ошибка при добавлении манги.",
                    reply_markup=admin_keyboard()
                )
        except Exception as e:
            print(f"Error creating manga: {e}")
            await message.answer(
                "❌ Ошибка при подключении к серверу.",
                reply_markup=admin_keyboard()
            )
    
    await state.clear()


# Upload Chapter Flow
@router.message(F.text == "📤 Загрузить главу")
async def upload_chapter_start(message: Message, state: FSMContext):
    """Start uploading chapter"""
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "📚 Введите ID манги:",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(AdminStates.waiting_for_chapter_manga_id)


@router.message(AdminStates.waiting_for_chapter_manga_id)
async def process_chapter_manga_id(message: Message, state: FSMContext):
    """Process manga ID for chapter"""
    try:
        manga_id = int(message.text)
        await state.update_data(manga_id=manga_id)
        await message.answer("🔢 Введите номер главы:")
        await state.set_state(AdminStates.waiting_for_chapter_number)
    except ValueError:
        await message.answer("❌ Неверный формат ID. Введите число:")


@router.message(AdminStates.waiting_for_chapter_number)
async def process_chapter_number(message: Message, state: FSMContext):
    """Process chapter number"""
    try:
        chapter_number = int(message.text)
        await state.update_data(chapter_number=chapter_number)
        await message.answer(
            "📄 Отправьте PDF файл главы:\n\n"
            "⚠️ Файл будет автоматически разбит на страницы и загружен в облако."
        )
        await state.set_state(AdminStates.waiting_for_chapter_pdf)
    except ValueError:
        await message.answer("❌ Неверный формат номера. Введите число:")


@router.message(AdminStates.waiting_for_chapter_pdf, F.document)
async def process_chapter_pdf(message: Message, state: FSMContext):
    """Process chapter PDF upload"""
    data = await state.get_data()
    
    # Download PDF
    file = await message.bot.get_file(message.document.file_id)
    file_path = f"temp_{message.from_user.id}.pdf"
    
    await message.bot.download_file(file.file_path, file_path)
    
    await message.answer("⏳ Обработка PDF и загрузка страниц...")
    
    # Upload to backend
    async with httpx.AsyncClient(timeout=300.0) as client:
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = await client.post(
                    f"{BACKEND_URL}/admin/chapter/upload",
                    files=files,
                    data={
                        "manga_id": data["manga_id"],
                        "chapter_number": data["chapter_number"]
                    }
                )
            
            # Clean up temp file
            if os.path.exists(file_path):
                os.remove(file_path)
            
            if response.status_code == 200:
                chapter_data = response.json()
                await message.answer(
                    f"✅ Глава успешно загружена!\n\n"
                    f"ID главы: {chapter_data.get('id')}\n"
                    f"Количество страниц: {chapter_data.get('pages_count')}",
                    reply_markup=admin_keyboard()
                )
            else:
                await message.answer(
                    "❌ Ошибка при загрузке главы.",
                    reply_markup=admin_keyboard()
                )
        except Exception as e:
            print(f"Error uploading chapter: {e}")
            if os.path.exists(file_path):
                os.remove(file_path)
            await message.answer(
                f"❌ Ошибка: {str(e)}",
                reply_markup=admin_keyboard()
            )
    
    await state.clear()


# View Complaints
@router.message(F.text == "📋 Список жалоб")
async def view_complaints(message: Message):
    """View user complaints"""
    if not is_admin(message.from_user.id):
        return
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BACKEND_URL}/admin/complaints")
            
            if response.status_code == 200:
                complaints = response.json()
                
                if not complaints:
                    await message.answer("📋 Жалоб нет.")
                    return
                
                text = "📋 <b>Список жалоб:</b>\n\n"
                for complaint in complaints[:10]:  # Show last 10
                    text += (
                        f"ID: {complaint['id']}\n"
                        f"От: {complaint['user_id']}\n"
                        f"Сообщение: {complaint['message']}\n"
                        f"Статус: {'✅ Решено' if complaint['resolved'] else '⏳ Ожидает'}\n"
                        f"{'─' * 30}\n"
                    )
                
                await message.answer(text)
            else:
                await message.answer("❌ Ошибка при получении жалоб.")
        except Exception as e:
            print(f"Error fetching complaints: {e}")
            await message.answer("❌ Ошибка при подключении к серверу.")
