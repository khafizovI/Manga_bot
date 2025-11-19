"""
Manga list handler for users
Shows manga list with links to mini web
"""
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from services.manga_service import manga_service
import config

router = Router()


@router.message(F.text == "📚 Manga ro'yxati")
async def show_manga_list(message: Message):
    """Show list of available manga"""
    try:
        # Get all manga from database
        manga_list = await manga_service.get_all_manga()
        
        if not manga_list:
            await message.answer(
                "📚 <b>Manga ro'yxati</b>\n\n"
                "❌ Hozircha manga yo'q.\n\n"
                "<i>Tez orada qo'shiladi!</i>"
            )
            return
        
        # Create message with manga list
        text = "📚 <b>Mavjud Mangalar</b>\n\n"
        text += f"Jami: {len(manga_list)} ta manga\n\n"
        
        # Create inline keyboard with manga links
        builder = InlineKeyboardBuilder()
        
        for manga in manga_list:
            # Get chapter count
            chapters = await manga_service.get_manga_chapters(manga.id)
            chapter_count = len(chapters)
            
            # Create button text
            button_text = f"📖 {manga.title} ({chapter_count} bob)"
            
            # Create web app link to manga details
            manga_url = f"{config.MINI_APP_URL}manga-details.html?id={manga.id}"
            
            builder.row(
                InlineKeyboardButton(
                    text=button_text,
                    url=manga_url
                )
            )
        
        # Add refresh button
        builder.row(
            InlineKeyboardButton(
                text="🔄 Yangilash",
                callback_data="refresh_manga_list"
            )
        )
        
        await message.answer(
            text,
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        print(f"Error showing manga list: {e}")
        await message.answer(
            "❌ Xatolik yuz berdi.\n"
            "Iltimos, keyinroq qayta urinib ko'ring."
        )


@router.callback_query(F.data == "refresh_manga_list")
async def refresh_manga_list(callback: F.CallbackQuery):
    """Refresh manga list"""
    await callback.answer("🔄 Yangilanmoqda...")
    
    try:
        # Get all manga from database
        manga_list = await manga_service.get_all_manga()
        
        if not manga_list:
            await callback.message.edit_text(
                "📚 <b>Manga ro'yxati</b>\n\n"
                "❌ Hozircha manga yo'q.\n\n"
                "<i>Tez orada qo'shiladi!</i>"
            )
            return
        
        # Create message with manga list
        text = "📚 <b>Mavjud Mangalar</b>\n\n"
        text += f"Jami: {len(manga_list)} ta manga\n\n"
        
        # Create inline keyboard with manga links
        builder = InlineKeyboardBuilder()
        
        for manga in manga_list:
            # Get chapter count
            chapters = await manga_service.get_manga_chapters(manga.id)
            chapter_count = len(chapters)
            
            # Create button text
            button_text = f"📖 {manga.title} ({chapter_count} bob)"
            
            # Create web app link to manga details
            manga_url = f"{config.MINI_APP_URL}manga-details.html?id={manga.id}"
            
            builder.row(
                InlineKeyboardButton(
                    text=button_text,
                    url=manga_url
                )
            )
        
        # Add refresh button
        builder.row(
            InlineKeyboardButton(
                text="🔄 Yangilash",
                callback_data="refresh_manga_list"
            )
        )
        
        await callback.message.edit_text(
            text,
            reply_markup=builder.as_markup()
        )
        
    except Exception as e:
        print(f"Error refreshing manga list: {e}")
        await callback.answer("❌ Xatolik yuz berdi", show_alert=True)
