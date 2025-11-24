from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import ADMINS
import httpx
import config
import os
import tempfile
import html
from database.services import DatabaseService
from database.admin_stats import AdminStats
from backend.models import PaymentType
from services.cloud_storage import cloud_storage
from services.manga_service import manga_service
from services.admin_service import admin_service
from backend.db import async_session_maker

router = Router()


class AdminStates(StatesGroup):
    """Admin panel states"""
    # Content management - PDF upload
    waiting_for_manga_pdf = State()
    waiting_for_manga_title = State()
    waiting_for_manga_description = State()
    
    # Content management - Manual chapter upload
    waiting_for_manga_cover = State()
    waiting_for_manga_title_manual = State()
    waiting_for_manga_description_manual = State()
    waiting_for_chapter_pdf = State()
    waiting_for_more_chapters = State()
    
    # Edit/Delete
    waiting_for_edit_manga_id = State()
    waiting_for_new_description = State()
    waiting_for_delete_manga_id = State()
    waiting_for_delete_multiple_ids = State()
    
    # Cloud storage selection
    waiting_for_cloud_selection = State()
    
    # User management
    waiting_for_user_id_to_find = State()
    waiting_for_user_id_to_grant = State()
    waiting_for_user_id_to_revoke = State()
    
    # Payment settings
    waiting_for_new_card_number = State()
    waiting_for_new_card_owner = State()
    waiting_for_new_price = State()
    
    # Admin management
    waiting_for_new_admin_id = State()
    waiting_for_remove_admin_id = State()


def admin_main_keyboard():
    """Main admin panel keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="📚 Kontent boshqaruvi")],
            [KeyboardButton(text="👥 Foydalanuvchilar"), KeyboardButton(text="💳 To'lov sozlamalari")],
            [KeyboardButton(text="☁️ Cloud Storage"), KeyboardButton(text="👨‍💼 Adminlar")],
            [KeyboardButton(text="❌ Yopish")]
        ],
        resize_keyboard=True
    )
    return keyboard



def content_management_keyboard():
    """Content management keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Manga qo'shish (Rasm + Boblar)")],
            [KeyboardButton(text="📚 Manga ro'yxati")],
            [KeyboardButton(text="🗑 Bitta o'chirish"), KeyboardButton(text="🗑 Ko'plab o'chirish")],
            [KeyboardButton(text="✏️ Tavsifni o'zgartirish")],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


def user_management_keyboard():
    """User management keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 Foydalanuvchini topish"), KeyboardButton(text="💳 Obuna berish")],
            [KeyboardButton(text="🚫 Obunani bekor qilish"), KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id in ADMINS


@router.message(Command("admin"))
async def admin_panel(message: Message, state: FSMContext):
    """Show admin panel"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin paneliga kirish huquqi yo'q.")
        return
    
    await state.clear()
    await message.answer(
        "🔧 <b>Admin Panel</b>\n\n"
        "Bo'limni tanlang:",
        reply_markup=admin_main_keyboard()
    )


@router.message(F.text == "❌ Yopish")
async def close_admin_panel(message: Message, state: FSMContext):
    """Close admin panel"""
    if not is_admin(message.from_user.id):
        return
    
    await state.clear()
    from keyboards import get_main_menu
    await message.answer(
        "Admin panel yopildi.",
        reply_markup=get_main_menu()
    )


@router.message(F.text == "🔙 Orqaga")
async def back_to_main(message: Message, state: FSMContext):
    """Back to main admin menu"""
    if not is_admin(message.from_user.id):
        return
    
    await state.clear()
    await message.answer(
        "🔧 <b>Admin Panel</b>\n\n"
        "Bo'limni tanlang:",
        reply_markup=admin_main_keyboard()
    )


# ==================== STATISTICS ====================

@router.message(F.text == "📊 Statistika")
async def show_statistics(message: Message):
    """Show admin statistics dashboard"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        # Get dashboard statistics
        stats = await AdminStats.get_dashboard_stats()
        
        # Get referral statistics
        from services.referral_service import referral_service
        referral_stats = await referral_service.get_admin_stats()
        
        # Format and send message
        stats_message = await AdminStats.format_dashboard_message(stats)
        
        # Add referral statistics
        referral_section = (
            f"\n\n👥 <b>Referal Statistikasi:</b>\n"
            f"• Jami taklif: {referral_stats['total_referrals']} ta\n"
            f"• Mukofotlar berildi: {referral_stats['total_rewards_given']} ta\n"
            f"• Jami kunlar: {referral_stats['total_days_granted']} kun\n"
            f"• Mukofot olganlar: {referral_stats['users_with_rewards']} ta foydalanuvchi\n"
            f"• Har 2 ta to'lovchi taklif = 1 oylik obuna BEPUL"
        )
        
        # Get donation statistics
        donation_stats = await DatabaseService.get_donation_stats()
        donation_section = (
            f"\n\n☕ <b>Donate Statistikasi:</b>\n"
            f"• Jami interaksiyalar: {donation_stats['total_interactions']} ta\n"
            f"• Donate bosildi: {donation_stats['donate_clicks']} ta\n"
            f"• Rad etildi: {donation_stats['declined_clicks']} ta\n"
            f"• Noyob donorlar: {donation_stats['unique_donors']} ta foydalanuvchi"
        )
        
        await message.answer(stats_message + referral_section + donation_section, reply_markup=admin_main_keyboard())
        
    except Exception as e:
        print(f"Error getting statistics: {e}")
        await message.answer(
            "❌ Statistikani yuklashda xatolik yuz berdi.\n"
            f"Xato: {e}",
            reply_markup=admin_main_keyboard()
        )


# ==================== CONTENT MANAGEMENT ====================

@router.message(F.text == "📚 Kontent boshqaruvi")
async def content_management(message: Message):
    """Show content management menu"""
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "📚 <b>Kontent boshqaruvi</b>\n\n"
        "Harakatni tanlang:",
        reply_markup=content_management_keyboard()
    )


@router.message(F.text == "➕ Manga/Manhwa qo'shish (PDF)")
async def add_manga_start(message: Message, state: FSMContext):
    """Start adding manga"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_manga_title)
    await message.answer(
        "📚 <b>Yangi manga qo'shish</b>\n\n"
        "Manga/Manhwa nomini yuboring:\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_manga_title)
async def process_manga_title(message: Message, state: FSMContext):
    """Process manga title"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    await state.update_data(title=message.text)
    await state.set_state(AdminStates.waiting_for_manga_description)
    await message.answer(
        f"✅ Nomi: <b>{message.text}</b>\n\n"
        "Endi tavsif yuboring:"
    )


@router.message(AdminStates.waiting_for_manga_description)
async def process_manga_description(message: Message, state: FSMContext):
    """Process manga description"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    await state.update_data(description=message.text)
    await state.set_state(AdminStates.waiting_for_manga_pdf)
    await message.answer(
        "✅ Tavsif qabul qilindi.\n\n"
        "Endi PDF faylni yuboring:"
    )


@router.message(AdminStates.waiting_for_manga_pdf, F.document)
async def process_manga_pdf(message: Message, state: FSMContext, bot: Bot):
    """Process manga PDF and upload to cloud storage"""
    if not is_admin(message.from_user.id):
        return
    
    # Check storage limit before processing
    can_upload, storage_stats = await cloud_storage.check_storage_limit(95.0)
    
    if not can_upload:
        await state.clear()
        stats_message = await cloud_storage.format_storage_stats_message(storage_stats)
        await message.answer(
            f"❌ <b>Xotira to'lgan!</b>\n\n"
            f"{stats_message}\n\n"
            f"📝 Eski mangalarni o'chirib, qaytadan urinib ko'ring.\n"
            f"Manga o'chirish: /admin → Kontent boshqaruvi → Ko'plab o'chirish",
            reply_markup=content_management_keyboard()
        )
        return
    
    data = await state.get_data()
    
    processing_msg = await message.answer(
        "⏳ <b>PDF qayta ishlanmoqda...</b>\n\n"
        "1️⃣ PDF yuklanmoqda...\n"
        "Bu biroz vaqt olishi mumkin."
    )
    
    try:
        # Download PDF file
        file = await bot.get_file(message.document.file_id)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            pdf_path = tmp_file.name
            await bot.download_file(file.file_path, pdf_path)
        
        await processing_msg.edit_text(
            "⏳ <b>PDF qayta ishlanmoqda...</b>\n\n"
            "✅ PDF yuklandi\n"
            "2️⃣ Rasmlarga aylantirilmoqda...\n"
        )
        
        # Create manga and upload to cloud
        result = await manga_service.create_manga_from_pdf(
            title=data['title'],
            description=data['description'],
            pdf_file_path=pdf_path
        )
        
        # Delete temporary file
        os.unlink(pdf_path)
        
        await processing_msg.edit_text(
            "⏳ <b>PDF qayta ishlanmoqda...</b>\n\n"
            "✅ PDF yuklandi\n"
            "✅ Rasmlarga aylantirildi\n"
            "3️⃣ Cloud storage ga yuklanmoqda...\n"
        )
        
        await state.clear()
        
        # Success message
        await message.answer(
            f"✅ <b>Manga muvaffaqiyatli qo'shildi!</b>\n\n"
            f"📚 Nomi: {result['title']}\n"
            f"📝 ID: {result['manga_id']}\n"
            f"📖 Chapter: {result['chapter_number']}\n"
            f"📄 Sahifalar: {result['total_pages']}\n\n"
            f"☁️ <i>Cloud storage ga yuklandi</i>",
            reply_markup=content_management_keyboard()
        )
        
    except Exception as e:
        await state.clear()
        safe_error = html.escape(str(e))
        await message.answer(
            f"❌ <b>Xatolik yuz berdi!</b>\n\n"
            f"Xato: {safe_error}\n\n"
            f"<i>Qaytadan urinib ko'ring.</i>",
            reply_markup=content_management_keyboard()
        )


@router.message(F.text == "➕ Manga qo'shish (Rasm + Boblar)")
async def add_manga_manual_start(message: Message, state: FSMContext):
    """Start adding manga manually with cover and chapters"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_manga_cover)
    await message.answer(
        "📚 <b>Yangi manga qo'shish</b>\n\n"
        "1️⃣ Manga muqova rasmini yuboring (JPEG/PNG):\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_manga_cover, F.photo)
async def process_manga_cover(message: Message, state: FSMContext, bot: Bot):
    """Process manga cover image"""
    if not is_admin(message.from_user.id):
        return
    
    # Get the largest photo
    photo = message.photo[-1]
    
    # Download photo
    file = await bot.get_file(photo.file_id)
    photo_bytes = await bot.download_file(file.file_path)
    
    # Save to state
    await state.update_data(cover_photo=photo_bytes.read())
    await state.set_state(AdminStates.waiting_for_manga_title_manual)
    
    await message.answer(
        "✅ Muqova rasmi qabul qilindi!\n\n"
        "2️⃣ Endi manga nomini yuboring:"
    )


@router.message(AdminStates.waiting_for_manga_title_manual)
async def process_manga_title_manual(message: Message, state: FSMContext):
    """Process manga title"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    await state.update_data(title=message.text)
    await state.set_state(AdminStates.waiting_for_manga_description_manual)
    await message.answer(
        f"✅ Nomi: <b>{message.text}</b>\n\n"
        "3️⃣ Endi tavsif (description) yuboring:"
    )


@router.message(AdminStates.waiting_for_manga_description_manual)
async def process_manga_description_manual(message: Message, state: FSMContext):
    """Process manga description"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    await state.update_data(description=message.text, chapters=[])
    await state.set_state(AdminStates.waiting_for_chapter_pdf)
    await message.answer(
        "✅ Tavsif qabul qilindi.\n\n"
        "4️⃣ Endi 1-bobning PDF faylini yuboring:"
    )


@router.message(AdminStates.waiting_for_chapter_pdf, F.document)
async def process_chapter_pdf(message: Message, state: FSMContext, bot: Bot):
    """Process chapter PDF"""
    if not is_admin(message.from_user.id):
        return
    
    # Check storage limit before processing
    can_upload, storage_stats = await cloud_storage.check_storage_limit(95.0)
    
    if not can_upload:
        await state.clear()
        stats_message = await cloud_storage.format_storage_stats_message(storage_stats)
        await message.answer(
            f"❌ <b>Xotira to'lgan!</b>\n\n"
            f"{stats_message}\n\n"
            f"📝 Eski mangalarni o'chirib, qaytadan urinib ko'ring.\n"
            f"Manga o'chirish: /admin → Kontent boshqaruvi → Ko'plab o'chirish",
            reply_markup=content_management_keyboard()
        )
        return
    
    data = await state.get_data()
    chapters = data.get('chapters', [])
    chapter_number = len(chapters) + 1
    
    processing_msg = await message.answer(
        f"⏳ {chapter_number}-bob qayta ishlanmoqda...\n"
        "Iltimos kuting..."
    )
    
    try:
        # Download PDF
        file = await bot.get_file(message.document.file_id)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            pdf_path = tmp_file.name
            await bot.download_file(file.file_path, pdf_path)
        
        # Save PDF path for this chapter
        chapters.append({
            'number': chapter_number,
            'pdf_path': pdf_path
        })
        
        await state.update_data(chapters=chapters)
        await processing_msg.delete()
        
        # Ask if want to add more chapters
        keyboard = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="➕ Yana bob qo'shish")],
                [KeyboardButton(text="✅ Tugallash va saqlash")]
            ],
            resize_keyboard=True
        )
        
        await message.answer(
            f"✅ {chapter_number}-bob qabul qilindi!\n\n"
            f"Jami boblar: {len(chapters)}\n\n"
            "Yana bob qo'shasizmi?",
            reply_markup=keyboard
        )
        await state.set_state(AdminStates.waiting_for_more_chapters)
        
    except Exception as e:
        await processing_msg.delete()
        await message.answer(f"❌ Xatolik: {e}")


@router.message(AdminStates.waiting_for_more_chapters, F.text == "➕ Yana bob qo'shish")
async def add_more_chapters(message: Message, state: FSMContext):
    """Add more chapters"""
    if not is_admin(message.from_user.id):
        return
    
    data = await state.get_data()
    next_chapter = len(data.get('chapters', [])) + 1
    
    await state.set_state(AdminStates.waiting_for_chapter_pdf)
    await message.answer(
        f"📄 {next_chapter}-bobning PDF faylini yuboring:",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="🔙 Orqaga")]],
            resize_keyboard=True
        )
    )


@router.message(AdminStates.waiting_for_more_chapters, F.text == "✅ Tugallash va saqlash")
async def finish_and_save_manga(message: Message, state: FSMContext):
    """Finish and save manga with all chapters"""
    if not is_admin(message.from_user.id):
        return
    
    data = await state.get_data()
    
    processing_msg = await message.answer(
        "⏳ <b>Manga saqlanmoqda...</b>\n\n"
        "1️⃣ Muqova yuklanmoqda...\n"
        "Bu biroz vaqt olishi mumkin."
    )
    
    try:
        # Upload cover image
        manga_slug = data['title'].lower().replace(' ', '-').replace('/', '-')
        cover_url = await cloud_storage.upload_cover_image(data['cover_photo'], manga_slug)
        
        await processing_msg.edit_text(
            "⏳ <b>Manga saqlanmoqda...</b>\n\n"
            "✅ Muqova yuklandi\n"
            "2️⃣ Boblar qayta ishlanmoqda...\n"
        )
        
        # Create manga in database
        async with async_session_maker() as session:
            from backend.models import Manga, Chapter
            
            manga = Manga(
                title=data['title'],
                cover_url=cover_url,
                description=data['description']
            )
            session.add(manga)
            await session.flush()
            
            # Process each chapter
            for ch_data in data['chapters']:
                # Upload chapter PDF as images
                page_urls = await cloud_storage.upload_pdf_as_images(
                    ch_data['pdf_path'],
                    manga_slug,
                    ch_data['number']
                )
                
                # Create chapter
                chapter = Chapter(
                    manga_id=manga.id,
                    number=ch_data['number'],
                    pages_manifest={"pages": page_urls}
                )
                session.add(chapter)
                
                # Delete temp PDF
                os.unlink(ch_data['pdf_path'])
                
                await processing_msg.edit_text(
                    f"⏳ <b>Manga saqlanmoqda...</b>\n\n"
                    f"✅ Muqova yuklandi\n"
                    f"✅ {ch_data['number']}/{len(data['chapters'])} bob yuklandi\n"
                )
            
            await session.commit()
            await session.refresh(manga)
            
            await state.clear()
            
            await message.answer(
                f"✅ <b>Manga muvaffaqiyatli qo'shildi!</b>\n\n"
                f"📚 Nomi: {manga.title}\n"
                f"🆔 ID: {manga.id}\n"
                f"📖 Boblar: {len(data['chapters'])}\n\n"
                f"☁️ <i>Cloud storage ga yuklandi</i>",
                reply_markup=content_management_keyboard()
            )
        
    except Exception as e:
        await state.clear()
        safe_error = html.escape(str(e))
        await message.answer(
            f"❌ <b>Xatolik yuz berdi!</b>\n\n"
            f"Xato: {safe_error}\n\n"
            f"<i>Qaytadan urinib ko'ring.</i>",
            reply_markup=content_management_keyboard()
        )


@router.message(F.text == "✏️ Tavsifni o'zgartirish")
async def edit_description_start(message: Message, state: FSMContext):
    """Start editing description"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_edit_manga_id)
    await message.answer(
        "✏️ <b>Tavsifni o'zgartirish</b>\n\n"
        "Manga ID raqamini yuboring:\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_edit_manga_id)
async def process_edit_manga_id(message: Message, state: FSMContext):
    """Process manga ID for editing"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    try:
        manga_id = int(message.text)
        await state.update_data(manga_id=manga_id)
        await state.set_state(AdminStates.waiting_for_new_description)
        await message.answer(
            f"✅ Manga ID: {manga_id}\n\n"
            "Yangi tavsifni yuboring:"
        )
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Raqam kiriting:")


@router.message(AdminStates.waiting_for_new_description)
async def process_new_description(message: Message, state: FSMContext):
    """Process new description"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    data = await state.get_data()
    await state.clear()
    
    await message.answer(
        f"✅ <b>Tavsif yangilandi!</b>\n\n"
        f"Manga ID: {data['manga_id']}\n"
        f"Yangi tavsif: {message.text[:100]}...\n\n"
        f"<i>Backend integratsiyasi kerak bo'ladi.</i>",
        reply_markup=content_management_keyboard()
    )


@router.message(F.text == "📚 Manga ro'yxati")
async def show_manga_list(message: Message):
    """Show list of all manga with IDs"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        # Get all manga from database
        manga_list = await manga_service.get_all_manga()
        
        if not manga_list:
            await message.answer(
                "📚 <b>Manga ro'yxati</b>\n\n"
                "❌ Hozircha manga yo'q.",
                reply_markup=content_management_keyboard()
            )
            return
        
        # Create message with manga list
        text = "📚 <b>Barcha Mangalar</b>\n\n"
        
        for manga in manga_list:
            # Get chapter count
            chapters = await manga_service.get_manga_chapters(manga.id)
            chapter_count = len(chapters)
            
            text += (
                f"🆔 <b>ID:</b> {manga.id}\n"
                f"📖 <b>Nomi:</b> {manga.title}\n"
                f"📝 <b>Tavsif:</b> {manga.description[:50]}...\n"
                f"📚 <b>Boblar:</b> {chapter_count} ta\n"
                f"📅 <b>Qo'shilgan:</b> {manga.created_at.strftime('%Y-%m-%d')}\n"
                f"{'─' * 30}\n\n"
            )
        
        text += f"<i>Jami: {len(manga_list)} ta manga</i>"
        
        await message.answer(text, reply_markup=content_management_keyboard())
        
    except Exception as e:
        print(f"Error showing manga list: {e}")
        await message.answer(
            f"❌ Xatolik yuz berdi: {e}",
            reply_markup=content_management_keyboard()
        )


@router.message(F.text == "🗑 Bitta o'chirish")
async def delete_single_manga_start(message: Message, state: FSMContext):
    """Start deleting single manga"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        # Show manga list first
        manga_list = await manga_service.get_all_manga()
        
        if not manga_list:
            await message.answer(
                "❌ O'chirish uchun manga yo'q.",
                reply_markup=content_management_keyboard()
            )
            return
        
        # Create short list
        text = "🗑 <b>Bitta Manga O'chirish</b>\n\n"
        text += "📚 <b>Mavjud mangalar:</b>\n\n"
        
        for manga in manga_list:
            chapters = await manga_service.get_manga_chapters(manga.id)
            text += f"🆔 {manga.id} - {manga.title} ({len(chapters)} bob)\n"
        
        text += (
            f"\n⚠️ <b>Ogohlantirish:</b> Bu amalni qaytarib bo'lmaydi!\n"
            f"Manga va uning barcha boblari o'chiriladi.\n\n"
            f"O'chirish uchun Manga ID raqamini yuboring:\n\n"
            f"Bekor qilish uchun: /cancel"
        )
        
        await state.set_state(AdminStates.waiting_for_delete_manga_id)
        await message.answer(text)
        
    except Exception as e:
        print(f"Error in delete_single_manga_start: {e}")
        await message.answer(
            f"❌ Xatolik: {e}",
            reply_markup=content_management_keyboard()
        )


@router.message(F.text == "🗑 Ko'plab o'chirish")
async def delete_multiple_manga_start(message: Message, state: FSMContext):
    """Start deleting multiple manga"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        # Show manga list first
        manga_list = await manga_service.get_all_manga()
        
        if not manga_list:
            await message.answer(
                "❌ O'chirish uchun manga yo'q.",
                reply_markup=content_management_keyboard()
            )
            return
        
        # Create list with checkboxes
        text = "🗑 <b>Ko'plab Manga O'chirish</b>\n\n"
        text += "📚 <b>Mavjud mangalar:</b>\n\n"
        
        for manga in manga_list:
            chapters = await manga_service.get_manga_chapters(manga.id)
            text += f"🆔 {manga.id} - {manga.title} ({len(chapters)} bob)\n"
        
        text += (
            f"\n⚠️ <b>Ogohlantirish:</b> Bu amalni qaytarib bo'lmaydi!\n"
            f"Barcha tanlangan mangalar va ularning boblari o'chiriladi.\n\n"
            f"📝 <b>O'chirish uchun ID raqamlarini yuboring:</b>\n"
            f"Masalan: <code>1,2,3</code> yoki <code>1 2 3</code>\n\n"
            f"Bekor qilish uchun: /cancel"
        )
        
        await state.set_state(AdminStates.waiting_for_delete_multiple_ids)
        await message.answer(text)
        
    except Exception as e:
        print(f"Error in delete_multiple_manga_start: {e}")
        await message.answer(
            f"❌ Xatolik: {e}",
            reply_markup=content_management_keyboard()
        )


@router.message(AdminStates.waiting_for_delete_manga_id)
async def process_delete_manga(message: Message, state: FSMContext):
    """Process single manga deletion"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    try:
        manga_id = int(message.text)
        
        # Get manga info before deleting
        manga = await manga_service.get_manga_by_id(manga_id)
        
        if not manga:
            await message.answer(
                f"❌ <b>Manga topilmadi!</b>\n\n"
                f"ID: {manga_id}\n\n"
                f"Iltimos, to'g'ri ID kiriting."
            )
            return
        
        # Show confirmation
        processing_msg = await message.answer(
            f"🗑 <b>O'chirilmoqda...</b>\n\n"
            f"📚 {manga.title}\n"
            f"🆔 ID: {manga_id}\n\n"
            f"Iltimos kuting..."
        )
        
        # Delete manga (this will delete from database and cloud storage)
        success = await manga_service.delete_manga(manga_id)
        
        await state.clear()
        
        if success:
            await processing_msg.edit_text(
                f"✅ <b>Manga muvaffaqiyatli o'chirildi!</b>\n\n"
                f"📚 Nomi: {manga.title}\n"
                f"🆔 ID: {manga_id}\n\n"
                f"☁️ Cloud storage dan ham o'chirildi.\n"
                f"🗄 Ma'lumotlar bazadan o'chirildi."
            )
        else:
            await processing_msg.edit_text(
                f"❌ <b>Xatolik yuz berdi!</b>\n\n"
                f"Manga o'chirilmadi. Qaytadan urinib ko'ring."
            )
        
        await message.answer(
            "Yana manga o'chirasizmi?",
            reply_markup=content_management_keyboard()
        )
        
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Raqam kiriting:")
    except Exception as e:
        await state.clear()
        print(f"Error deleting manga: {e}")
        await message.answer(
            f"❌ <b>Xatolik yuz berdi!</b>\n\n"
            f"Xato: {str(e)}",
            reply_markup=content_management_keyboard()
        )


@router.message(AdminStates.waiting_for_delete_multiple_ids)
async def process_delete_multiple_manga(message: Message, state: FSMContext):
    """Process multiple manga deletion"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=content_management_keyboard())
        return
    
    try:
        # Parse IDs from text (support comma or space separated)
        text = message.text.replace(',', ' ')
        manga_ids = [int(id_str.strip()) for id_str in text.split() if id_str.strip().isdigit()]
        
        if not manga_ids:
            await message.answer("❌ ID raqamlari topilmadi. Masalan: 1,2,3 yoki 1 2 3")
            return
        
        # Show confirmation
        processing_msg = await message.answer(
            f"🗑 <b>Ko'plab manga o'chirilmoqda...</b>\n\n"
            f"📝 Tanlangan: {len(manga_ids)} ta manga\n"
            f"🆔 IDlar: {', '.join(map(str, manga_ids))}\n\n"
            f"Iltimos kuting..."
        )
        
        # Delete each manga
        deleted_count = 0
        failed_count = 0
        deleted_titles = []
        failed_ids = []
        
        for manga_id in manga_ids:
            try:
                # Get manga info
                manga = await manga_service.get_manga_by_id(manga_id)
                
                if not manga:
                    failed_ids.append(manga_id)
                    failed_count += 1
                    continue
                
                # Delete manga
                success = await manga_service.delete_manga(manga_id)
                
                if success:
                    deleted_count += 1
                    deleted_titles.append(f"{manga.title} (ID: {manga_id})")
                    
                    # Update progress
                    await processing_msg.edit_text(
                        f"🗑 <b>O'chirilmoqda...</b>\n\n"
                        f"✅ O'chirildi: {deleted_count}/{len(manga_ids)}\n"
                        f"❌ Xato: {failed_count}\n\n"
                        f"Iltimos kuting..."
                    )
                else:
                    failed_ids.append(manga_id)
                    failed_count += 1
                    
            except Exception as e:
                print(f"Error deleting manga {manga_id}: {e}")
                failed_ids.append(manga_id)
                failed_count += 1
        
        await state.clear()
        
        # Show final result
        result_text = f"🗑 <b>O'chirish yakunlandi!</b>\n\n"
        result_text += f"✅ Muvaffaqiyatli: {deleted_count} ta\n"
        result_text += f"❌ Xato: {failed_count} ta\n\n"
        
        if deleted_titles:
            result_text += "📚 <b>O'chirilgan mangalar:</b>\n"
            for title in deleted_titles[:10]:  # Show max 10
                result_text += f"• {title}\n"
            if len(deleted_titles) > 10:
                result_text += f"<i>... va yana {len(deleted_titles) - 10} ta</i>\n"
            result_text += "\n"
        
        if failed_ids:
            result_text += f"⚠️ <b>O'chirilmagan IDlar:</b> {', '.join(map(str, failed_ids))}\n\n"
        
        result_text += "☁️ Cloud storage dan ham o'chirildi.\n"
        result_text += "🗄 Ma'lumotlar bazadan o'chirildi."
        
        await processing_msg.edit_text(result_text)
        
        await message.answer(
            "Yana manga o'chirasizmi?",
            reply_markup=content_management_keyboard()
        )
        
    except ValueError:
        await message.answer("❌ Noto'g'ri format. Masalan: 1,2,3 yoki 1 2 3")
    except Exception as e:
        await state.clear()
        print(f"Error deleting multiple manga: {e}")
        await message.answer(
            f"❌ <b>Xatolik yuz berdi!</b>\n\n"
            f"Xato: {str(e)}",
            reply_markup=content_management_keyboard()
        )


# ==================== USER MANAGEMENT ====================

@router.message(F.text == "👥 Foydalanuvchilar")
async def user_management(message: Message):
    """Show user management menu"""
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "👥 <b>Foydalanuvchilar boshqaruvi</b>\n\n"
        "Harakatni tanlang:",
        reply_markup=user_management_keyboard()
    )


@router.message(F.text == "🔍 Foydalanuvchini topish")
async def find_user_start(message: Message, state: FSMContext):
    """Start finding user"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_user_id_to_find)
    await message.answer(
        "🔍 <b>Foydalanuvchini topish</b>\n\n"
        "Foydalanuvchi ID raqamini yuboring:\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_user_id_to_find)
async def process_find_user(message: Message, state: FSMContext):
    """Process user search"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=user_management_keyboard())
        return
    
    try:
        user_id = int(message.text)
        await state.clear()
        
        # Get user stats from database
        stats = await DatabaseService.get_user_stats(user_id)
        
        if not stats["exists"]:
            await message.answer(
                f"❌ <b>Foydalanuvchi topilmadi</b>\n\n"
                f"🆔 ID: {user_id}\n\n"
                f"Bu foydalanuvchi botdan foydalanmagan.",
                reply_markup=user_management_keyboard()
            )
            return
        
        # Format subscription info
        if stats["has_active_subscription"]:
            subscription_text = f"✅ Faol ({stats['subscription_until'].strftime('%Y-%m-%d %H:%M')})"
        else:
            subscription_text = "❌ Yo'q"
        
        await message.answer(
            f"👤 <b>Foydalanuvchi ma'lumotlari</b>\n\n"
            f"🆔 ID: {stats['tg_id']}\n"
            f"📱 Username: @{stats['username'] or 'mavjud emas'}\n"
            f"💳 Obuna: {subscription_text}\n"
            f"📅 Ro'yxatdan o'tgan: {stats['created_at'].strftime('%Y-%m-%d %H:%M')}\n\n"
            f"💰 <b>To'lovlar:</b>\n"
            f"   Jami to'lovlar: {stats['total_payments']}\n"
            f"   Jami summa: {stats['total_amount_paid']:,} so'm",
            reply_markup=user_management_keyboard()
        )
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Raqam kiriting:")
    except Exception as e:
        print(f"Error finding user: {e}")
        await message.answer(
            "❌ Xatolik yuz berdi. Qaytadan urinib ko'ring.",
            reply_markup=user_management_keyboard()
        )


@router.message(F.text == "💳 Obuna berish")
async def grant_access_start(message: Message, state: FSMContext):
    """Start granting access"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_user_id_to_grant)
    await message.answer(
        "💳 <b>Obuna berish</b>\n\n"
        "Foydalanuvchi ID raqamini yuboring:\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_user_id_to_grant)
async def process_grant_access(message: Message, state: FSMContext, bot):
    """Process granting access"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=user_management_keyboard())
        return
    
    try:
        user_id = int(message.text)
        await state.clear()
        
        # Grant subscription in database
        expiry_date = await DatabaseService.grant_subscription(user_id, days=30)
        
        # Parse monthly price (remove commas and convert to int)
        try:
            amount = int(config.MONTHLY_PRICE.replace(",", "").replace(" ", ""))
        except:
            amount = 30000  # Default amount
        
        # Create payment record
        await DatabaseService.create_payment(
            tg_id=user_id,
            amount=amount,
            payment_type=PaymentType.subscribe
        )
        
        # Check if this user was referred and trigger reward check
        from services.referral_service import referral_service
        user = await DatabaseService.get_user_by_tg_id(user_id)
        if user and user.referred_by:
            # Check if referrer should get a reward
            reward_result = await referral_service.check_and_grant_reward(user.referred_by, bot)
            
            if reward_result["reward_granted"]:
                # Notify referrer
                try:
                    await bot.send_message(
                        user.referred_by,
                        f"🎉 <b>Tabriklaymiz!</b>\n\n"
                        f"Sizning {reward_result['total_paying_referrals']} ta do'stingiz obuna sotib oldi!\n"
                        f"🎁 Mukofot: <b>1 oylik obuna BEPUL!</b>\n\n"
                        f"Obunangiz avtomatik uzaytirildi. Davom eting! 🚀"
                    )
                except Exception as e:
                    print(f"Could not notify referrer: {e}")
        
        # Send notification to user
        try:
            await bot.send_message(
                user_id,
                "🎉 <b>Tabriklaymiz!</b>\n\n"
                "Sizga 1 oylik obuna berildi!\n\n"
                f"⏰ Muddati: 30 kun\n"
                f"📅 Tugash sanasi: {expiry_date.strftime('%Y-%m-%d %H:%M')}\n\n"
                "Endi barcha manga va manhwalarni to'liq o'qishingiz mumkin! 📚"
            )
            notification_status = "✅ Foydalanuvchiga xabar yuborildi"
        except Exception as e:
            notification_status = f"⚠️ Foydalanuvchiga xabar yuborilmadi: {e}"
        
        # Confirm to admin
        await message.answer(
            f"✅ <b>Obuna berildi!</b>\n\n"
            f"👤 Foydalanuvchi ID: {user_id}\n"
            f"⏰ Muddati: 30 kun\n"
            f"📅 Tugash sanasi: {expiry_date.strftime('%Y-%m-%d %H:%M')}\n"
            f"💰 To'lov: {amount:,} so'm\n\n"
            f"{notification_status}\n\n"
            f"✅ Ma'lumotlar bazaga saqlandi.",
            reply_markup=user_management_keyboard()
        )
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Raqam kiriting:")
    except Exception as e:
        print(f"Error granting subscription: {e}")
        await message.answer(
            f"❌ Xatolik yuz berdi: {e}\n"
            "Qaytadan urinib ko'ring.",
            reply_markup=user_management_keyboard()
        )


@router.message(F.text == "🚫 Obunani bekor qilish")
async def revoke_access_start(message: Message, state: FSMContext):
    """Start revoking access"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_user_id_to_revoke)
    await message.answer(
        "🚫 <b>Obunani bekor qilish</b>\n\n"
        "Foydalanuvchi ID raqamini yuboring:\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_user_id_to_revoke)
async def process_revoke_access(message: Message, state: FSMContext, bot):
    """Process revoking access"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=user_management_keyboard())
        return
    
    try:
        user_id = int(message.text)
        await state.clear()
        
        # Revoke subscription in database
        success = await DatabaseService.revoke_subscription(user_id)
        
        if not success:
            await message.answer(
                f"❌ <b>Foydalanuvchi topilmadi</b>\n\n"
                f"🆔 ID: {user_id}\n\n"
                f"Bu foydalanuvchi botdan foydalanmagan.",
                reply_markup=user_management_keyboard()
            )
            return
        
        # Send notification to user
        try:
            await bot.send_message(
                user_id,
                "⚠️ <b>Obuna bekor qilindi</b>\n\n"
                "Sizning obunangiz bekor qilindi.\n\n"
                "Agar savollaringiz bo'lsa, '💬 Fikr-mulohaza' tugmasini bosing."
            )
            notification_status = "✅ Foydalanuvchiga xabar yuborildi"
        except Exception as e:
            notification_status = f"⚠️ Foydalanuvchiga xabar yuborilmadi: {e}"
        
        # Confirm to admin
        await message.answer(
            f"✅ <b>Obuna bekor qilindi!</b>\n\n"
            f"👤 Foydalanuvchi ID: {user_id}\n"
            f"💳 Obuna: O'chirildi\n\n"
            f"{notification_status}\n\n"
            f"✅ Ma'lumotlar bazaga saqlandi.",
            reply_markup=user_management_keyboard()
        )
    except ValueError:
        await message.answer("❌ Noto'g'ri ID. Raqam kiriting:")
    except Exception as e:
        print(f"Error revoking subscription: {e}")
        await message.answer(
            f"❌ Xatolik yuz berdi: {e}\n"
            "Qaytadan urinib ko'ring.",
            reply_markup=user_management_keyboard()
        )


# ==================== PAYMENT SETTINGS ====================

def payment_settings_keyboard():
    """Payment settings keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="💳 Karta raqamini o'zgartirish"),
                KeyboardButton(text="👤 Karta egasini o'zgartirish")
            ],
            [
                KeyboardButton(text="💰 Narxni o'zgartirish"),
                KeyboardButton(text="📊 Joriy sozlamalar")
            ],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


@router.message(F.text == "💳 To'lov sozlamalari")
async def payment_settings(message: Message):
    """Show payment settings menu"""
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "💳 <b>To'lov sozlamalari</b>\n\n"
        "Harakatni tanlang:",
        reply_markup=payment_settings_keyboard()
    )


@router.message(F.text == "📊 Joriy sozlamalar")
async def show_current_settings(message: Message):
    """Show current payment settings"""
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        f"📊 <b>Joriy to'lov sozlamalari:</b>\n\n"
        f"💳 <b>Karta 1:</b>\n"
        f"Raqam: <code>{config.PAYMENT_CARD_NUMBER}</code>\n"
        f"Egasi: <b>{config.PAYMENT_CARD_OWNER}</b>\n\n"
        f"💳 <b>Karta 2:</b>\n"
        f"Raqam: <code>{config.PAYMENT_CARD_NUMBER_2}</code>\n"
        f"Egasi: <b>{config.PAYMENT_CARD_OWNER_2}</b>\n\n"
        f"💰 Oylik narx:\n"
        f"<b>{config.MONTHLY_PRICE} so'm</b>\n\n"
        f"ℹ️ <i>Foydalanuvchilarga tasodifiy karta beriladi (50/50)</i>",
        reply_markup=payment_settings_keyboard()
    )


@router.message(F.text == "💳 Karta raqamini o'zgartirish")
async def change_card_number_start(message: Message, state: FSMContext):
    """Start changing card number"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_new_card_number)
    await message.answer(
        "💳 <b>Yangi karta raqamini kiriting:</b>\n\n"
        "Format: 8600 1234 5678 9012\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_new_card_number)
async def process_new_card_number(message: Message, state: FSMContext):
    """Process new card number"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=payment_settings_keyboard())
        return
    
    # Update card number in config
    config.PAYMENT_CARD_NUMBER = message.text
    await state.clear()
    
    await message.answer(
        f"✅ <b>Karta raqami yangilandi!</b>\n\n"
        f"Yangi raqam:\n"
        f"<code>{message.text}</code>",
        reply_markup=payment_settings_keyboard()
    )


@router.message(F.text == "👤 Karta egasini o'zgartirish")
async def change_card_owner_start(message: Message, state: FSMContext):
    """Start changing card owner"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_new_card_owner)
    await message.answer(
        "👤 <b>Yangi karta egasi nomini kiriting:</b>\n\n"
        "Format: ALISHER VALIYEV\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_new_card_owner)
async def process_new_card_owner(message: Message, state: FSMContext):
    """Process new card owner"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=payment_settings_keyboard())
        return
    
    # Update card owner in config
    config.PAYMENT_CARD_OWNER = message.text.upper()
    await state.clear()
    
    await message.answer(
        f"✅ <b>Karta egasi yangilandi!</b>\n\n"
        f"Yangi ism:\n"
        f"<b>{message.text.upper()}</b>",
        reply_markup=payment_settings_keyboard()
    )


@router.message(F.text == "💰 Narxni o'zgartirish")
async def change_price_start(message: Message, state: FSMContext):
    """Start changing price"""
    if not is_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_new_price)
    await message.answer(
        "💰 <b>Yangi oylik narxni kiriting:</b>\n\n"
        "Format: 30,000\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_new_price)
async def process_new_price(message: Message, state: FSMContext):
    """Process new price"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=payment_settings_keyboard())
        return
    
    # Update price in config
    config.MONTHLY_PRICE = message.text
    await state.clear()
    
    await message.answer(
        f"✅ <b>Narx yangilandi!</b>\n\n"
        f"Yangi narx:\n"
        f"<b>{message.text} so'm</b>",
        reply_markup=payment_settings_keyboard()
    )


# ==================== CLOUD STORAGE STATS ====================

def cloud_storage_keyboard():
    """Cloud storage management keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Barcha Cloud Statistika")],
            [KeyboardButton(text="🔄 Cloud Tanlash"), KeyboardButton(text="📍 Faol Cloud")],
            [KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


@router.message(F.text == "☁️ Cloud Storage")
async def show_cloud_storage_menu(message: Message):
    """Show cloud storage management menu"""
    if not is_admin(message.from_user.id):
        return
    
    await message.answer(
        "☁️ <b>Cloud Storage Boshqaruvi</b>\n\n"
        "Harakatni tanlang:",
        reply_markup=cloud_storage_keyboard()
    )


@router.message(F.text == "📊 Barcha Cloud Statistika")
async def show_all_clouds_stats(message: Message):
    """Show statistics for all cloud storages"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        processing_msg = await message.answer("⏳ Statistika yuklanmoqda...")
        
        # Get stats for all clouds
        all_stats = await cloud_storage.get_all_clouds_stats()
        
        # Format message
        text = "☁️ <b>Barcha Cloud Storage Statistikasi</b>\n\n"
        
        for stats in all_stats:
            # Status emoji
            if stats['usage_percentage'] < 50:
                status_emoji = "🟢"
            elif stats['usage_percentage'] < 80:
                status_emoji = "🟡"
            elif stats['usage_percentage'] < 95:
                status_emoji = "🟠"
            else:
                status_emoji = "🔴"
            
            # Active indicator
            active_indicator = " ✅ <b>(FAOL)</b>" if stats['is_active'] else ""
            
            text += (
                f"{status_emoji} <b>{stats['cloud_name']}</b>{active_indicator}\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"📊 Ishlatilgan: {stats['total_size_gb']} GB / {stats['storage_limit_gb']} GB\n"
                f"📈 Foiz: {stats['usage_percentage']}%\n"
                f"💾 Bo'sh joy: {stats['available_gb']} GB\n"
                f"📁 Fayllar: {stats['file_count']:,} ta\n\n"
            )
        
        # Total stats
        total_used = sum(s['total_size_gb'] for s in all_stats)
        total_limit = sum(s['storage_limit_gb'] for s in all_stats)
        total_files = sum(s['file_count'] for s in all_stats)
        
        text += (
            f"📊 <b>JAMI:</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"💾 Jami ishlatilgan: {total_used:.2f} GB\n"
            f"📦 Jami limit: {total_limit:.2f} GB\n"
            f"📁 Jami fayllar: {total_files:,} ta\n"
            f"📈 O'rtacha foiz: {(total_used/total_limit*100):.1f}%"
        )
        
        await processing_msg.delete()
        await message.answer(text, reply_markup=cloud_storage_keyboard())
        
    except Exception as e:
        print(f"Error getting all clouds stats: {e}")
        await message.answer(
            f"❌ Xatolik yuz berdi: {e}",
            reply_markup=cloud_storage_keyboard()
        )


@router.message(F.text == "📍 Faol Cloud")
async def show_active_cloud(message: Message):
    """Show active cloud storage info"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        stats = await cloud_storage.get_storage_stats()
        stats_message = await cloud_storage.format_storage_stats_message(stats)
        
        active_text = (
            f"✅ <b>Faol Cloud Storage</b>\n\n"
            f"🆔 Cloud ID: {cloud_storage.active_cloud_id}\n"
            f"📛 Nomi: {cloud_storage.active_cloud_name}\n"
            f"🪣 Bucket: {cloud_storage.bucket_name}\n\n"
            f"{stats_message}"
        )
        
        await message.answer(active_text, reply_markup=cloud_storage_keyboard())
        
    except Exception as e:
        print(f"Error getting active cloud stats: {e}")
        await message.answer(
            f"❌ Xatolik yuz berdi: {e}",
            reply_markup=cloud_storage_keyboard()
        )


@router.message(F.text == "🔄 Cloud Tanlash")
async def select_cloud_start(message: Message, state: FSMContext):
    """Start cloud selection process"""
    if not is_admin(message.from_user.id):
        return
    
    try:
        # Get stats for all clouds
        all_stats = await cloud_storage.get_all_clouds_stats()
        
        text = "🔄 <b>Cloud Storage Tanlash</b>\n\n"
        text += "📊 <b>Mavjud cloudlar:</b>\n\n"
        
        for stats in all_stats:
            status_emoji = "🟢" if stats['usage_percentage'] < 80 else "🟠" if stats['usage_percentage'] < 95 else "🔴"
            active = " ✅ (Faol)" if stats['is_active'] else ""
            
            text += (
                f"{status_emoji} <b>{stats['cloud_name']}</b>{active}\n"
                f"   📊 {stats['usage_percentage']}% | "
                f"💾 {stats['available_gb']} GB bo'sh\n\n"
            )
        
        text += (
            f"📝 Yangi faol cloud ID raqamini yuboring (1, 2 yoki 3):\n\n"
            f"Bekor qilish uchun: /cancel"
        )
        
        await state.set_state(AdminStates.waiting_for_cloud_selection)
        await message.answer(text)
        
    except Exception as e:
        print(f"Error in select_cloud_start: {e}")
        await message.answer(
            f"❌ Xatolik: {e}",
            reply_markup=cloud_storage_keyboard()
        )


@router.message(AdminStates.waiting_for_cloud_selection)
async def process_cloud_selection(message: Message, state: FSMContext):
    """Process cloud selection"""
    if not is_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=cloud_storage_keyboard())
        return
    
    try:
        cloud_id = int(message.text)
        
        if cloud_id not in [1, 2, 3]:
            await message.answer("❌ Noto'g'ri ID. 1, 2 yoki 3 kiriting:")
            return
        
        # Switch cloud
        success = cloud_storage.switch_cloud(cloud_id)
        
        if success:
            # Update config file
            import os
            env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
            
            # Read .env file
            with open(env_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Update ACTIVE_CLOUD_STORAGE
            updated = False
            for i, line in enumerate(lines):
                if line.startswith('ACTIVE_CLOUD_STORAGE='):
                    lines[i] = f'ACTIVE_CLOUD_STORAGE={cloud_id}\n'
                    updated = True
                    break
            
            # Add if not exists
            if not updated:
                lines.append(f'\nACTIVE_CLOUD_STORAGE={cloud_id}\n')
            
            # Write back
            with open(env_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            await state.clear()
            
            await message.answer(
                f"✅ <b>Cloud o'zgartirildi!</b>\n\n"
                f"🆔 Yangi faol cloud: {cloud_storage.active_cloud_name}\n"
                f"📛 Bucket: {cloud_storage.bucket_name}\n\n"
                f"⚠️ Barcha yangi mangalar endi shu cloudga yuklanadi.",
                reply_markup=cloud_storage_keyboard()
            )
        else:
            await message.answer("❌ Cloud o'zgartirishda xatolik.")
        
    except ValueError:
        await message.answer("❌ Noto'g'ri format. Raqam kiriting (1, 2 yoki 3):")
    except Exception as e:
        await state.clear()
        print(f"Error switching cloud: {e}")
        await message.answer(
            f"❌ Xatolik: {e}",
            reply_markup=cloud_storage_keyboard()
        )


# ==================== ADMIN MANAGEMENT ====================

def admin_management_keyboard():
    """Admin management keyboard"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Admin qo'shish"), KeyboardButton(text="📋 Adminlar ro'yxati")],
            [KeyboardButton(text="➖ Admin o'chirish"), KeyboardButton(text="🔙 Orqaga")]
        ],
        resize_keyboard=True
    )
    return keyboard


@router.message(F.text == "👨‍💼 Adminlar")
async def admin_management_menu(message: Message):
    """Show admin management menu"""
    if not await admin_service.is_super_admin(message.from_user.id):
        await message.answer(
            "❌ Sizda admin boshqaruv huquqi yo'q.\n"
            "Faqat super adminlar boshqa adminlarni boshqarishi mumkin."
        )
        return
    
    await message.answer(
        "👨‍💼 <b>Admin boshqaruvi</b>\n\n"
        "Harakatni tanlang:",
        reply_markup=admin_management_keyboard()
    )


@router.message(F.text == "📋 Adminlar ro'yxati")
async def list_admins(message: Message):
    """Show list of all admins"""
    if not await admin_service.is_super_admin(message.from_user.id):
        return
    
    try:
        admins = await admin_service.get_all_admins()
        admin_list_msg = await admin_service.format_admin_list_message(admins)
        
        await message.answer(admin_list_msg, reply_markup=admin_management_keyboard())
        
    except Exception as e:
        await message.answer(
            f"❌ Xatolik: {e}",
            reply_markup=admin_management_keyboard()
        )


@router.message(F.text == "➕ Admin qo'shish")
async def add_admin_start(message: Message, state: FSMContext):
    """Start adding new admin"""
    if not await admin_service.is_super_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_new_admin_id)
    await message.answer(
        "➕ <b>Yangi admin qo'shish</b>\n\n"
        "Yangi admin Telegram ID raqamini yuboring:\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_new_admin_id)
async def process_new_admin_id(message: Message, state: FSMContext):
    """Process new admin ID"""
    if not await admin_service.is_super_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=admin_management_keyboard())
        return
    
    try:
        new_admin_id = int(message.text)
        
        # Check if already admin
        if await admin_service.is_admin(new_admin_id):
            await state.clear()
            await message.answer(
                "⚠️ Bu foydalanuvchi allaqachon admin!",
                reply_markup=admin_management_keyboard()
            )
            return
        
        # Get user info from database
        user = await DatabaseService.get_user_by_tg_id(new_admin_id)
        username = user.username if user else None
        
        # Add as admin
        success = await admin_service.add_admin(
            tg_id=new_admin_id,
            username=username,
            added_by=message.from_user.id,
            is_super_admin=False  # New admins are not super admins by default
        )
        
        await state.clear()
        
        if success:
            username_display = f"@{username}" if username else f"ID: {new_admin_id}"
            await message.answer(
                f"✅ <b>Yangi admin qo'shildi!</b>\n\n"
                f"Admin: {username_display}\n"
                f"ID: {new_admin_id}\n\n"
                f"<i>Endi bu foydalanuvchi admin paneliga kirishi mumkin.</i>",
                reply_markup=admin_management_keyboard()
            )
        else:
            await message.answer(
                "❌ Xatolik yuz berdi.",
                reply_markup=admin_management_keyboard()
            )
        
    except ValueError:
        await message.answer(
            "❌ Noto'g'ri format! Faqat raqam kiriting.\n"
            "Qaytadan urinib ko'ring:"
        )


@router.message(F.text == "➖ Admin o'chirish")
async def remove_admin_start(message: Message, state: FSMContext):
    """Start removing admin"""
    if not await admin_service.is_super_admin(message.from_user.id):
        return
    
    await state.set_state(AdminStates.waiting_for_remove_admin_id)
    await message.answer(
        "➖ <b>Admin o'chirish</b>\n\n"
        "O'chirish uchun admin Telegram ID raqamini yuboring:\n\n"
        "⚠️ Asosiy adminlarni o'chirib bo'lmaydi!\n\n"
        "Bekor qilish uchun: /cancel"
    )


@router.message(AdminStates.waiting_for_remove_admin_id)
async def process_remove_admin_id(message: Message, state: FSMContext):
    """Process admin removal"""
    if not await admin_service.is_super_admin(message.from_user.id):
        return
    
    if message.text == "/cancel":
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=admin_management_keyboard())
        return
    
    try:
        admin_id_to_remove = int(message.text)
        
        # Cannot remove yourself
        if admin_id_to_remove == message.from_user.id:
            await state.clear()
            await message.answer(
                "❌ O'zingizni admin ro'yxatidan o'chira olmaysiz!",
                reply_markup=admin_management_keyboard()
            )
            return
        
        # Remove admin
        success = await admin_service.remove_admin(admin_id_to_remove)
        
        await state.clear()
        
        if success:
            await message.answer(
                f"✅ <b>Admin o'chirildi!</b>\n\n"
                f"ID: {admin_id_to_remove}\n\n"
                f"<i>Bu foydalanuvchi endi admin paneliga kira olmaydi.</i>",
                reply_markup=admin_management_keyboard()
            )
        else:
            await message.answer(
                "❌ Admin topilmadi yoki asosiy adminni o'chirib bo'lmaydi!",
                reply_markup=admin_management_keyboard()
            )
        
    except ValueError:
        await message.answer(
            "❌ Noto'g'ri format! Faqat raqam kiriting.\n"
            "Qaytadan urinib ko'ring:"
        )
