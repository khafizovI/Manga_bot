from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from config import MINI_APP_URL
import os

router = Router()


def get_main_menu():
    """Create main menu keyboard with web app button"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="📚 Войти в приложение",
                    web_app=WebAppInfo(url=MINI_APP_URL)
                )
            ],
            [
                KeyboardButton(text="💬 Обратная связь")
            ],
            [
                KeyboardButton(text="⭐ Подписка / Донат")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )
    return keyboard


@router.message(CommandStart())
async def cmd_start(message: Message):
    """
    Handle /start command
    Supports referral links: /start ref_123456789
    """
    args = message.text.split()
    referrer_id = None
    
    # Check for referral code
    if len(args) > 1 and args[1].startswith("ref_"):
        try:
            referrer_id = int(args[1].replace("ref_", ""))
        except ValueError:
            pass
    
    # Store referrer_id in user data for later use
    if referrer_id:
        # You can save this to database via API call
        welcome_text = (
            f"👋 Добро пожаловать, {message.from_user.first_name}!\n\n"
            f"Вы пришли по реферальной ссылке!\n"
            f"Откройте приложение и получите бонусы! 🎁\n\n"
            f"Выберите действие из меню ниже:"
        )
    else:
        welcome_text = (
            f"👋 Добро пожаловать, {message.from_user.first_name}!\n\n"
            f"Это бот для чтения манги.\n"
            f"Выберите действие из меню ниже:"
        )
    
    await message.answer(
        text=welcome_text,
        reply_markup=get_main_menu()
    )
