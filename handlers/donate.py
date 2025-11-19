from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from database.services import DatabaseService
from config import ADMIN_NAME, ADMIN_PAYMENT_URL, CARD_OR_ACCOUNT, PAYMENT_PROVIDER_URL

router = Router()


@router.message(F.text == "☕ Buy me a coffee")
async def show_donate_info(message: Message):
    """Show donation information with inline buttons"""
    # Create inline keyboard with Donate and No thanks buttons
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💳 Donate",
                    url=ADMIN_PAYMENT_URL
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ No thanks",
                    callback_data="donate_declined"
                )
            ]
        ]
    )
    
    # Donation message with admin payment info
    donate_text = (
        f"☕ <b>Buy me a coffee</b>\n\n"
        f"Agar sizga bot yoqqan bo'lsa, qahva uchun yordam qilishingiz mumkin!\n\n"
        f"💳 <b>To'lov ma'lumotlari:</b>\n"
        f"👤 Egasi: <code>{ADMIN_NAME}</code>\n"
        f"💰 Karta/Hisob: <code>{CARD_OR_ACCOUNT}</code>\n"
        f"🔗 To'lov tizimi: {PAYMENT_PROVIDER_URL}\n\n"
        f"<i>Har qanday yordam qadrlanadi! 🙏</i>"
    )
    
    await message.answer(
        text=donate_text,
        reply_markup=keyboard
    )


@router.callback_query(F.data == "donate_clicked")
async def handle_donate_clicked(callback: CallbackQuery):
    """Handle when user clicks Donate button (this is tracked via URL click)"""
    # Log the donation attempt
    await DatabaseService.log_donation_action(
        tg_id=callback.from_user.id,
        username=callback.from_user.username,
        method="clicked_donate"
    )
    
    await callback.answer("Rahmat! To'lov sahifasi ochilmoqda...", show_alert=False)


@router.callback_query(F.data == "donate_declined")
async def handle_donate_declined(callback: CallbackQuery):
    """Handle when user clicks No thanks button"""
    # Log the decline
    await DatabaseService.log_donation_action(
        tg_id=callback.from_user.id,
        username=callback.from_user.username,
        method="declined"
    )
    
    # Edit the message to show friendly response
    await callback.message.edit_text(
        "😊 <b>Muammo yo'q!</b>\n\n"
        "Baribir rahmat! Botdan foydalanishda davom eting! 🚀"
    )
    
    await callback.answer()
