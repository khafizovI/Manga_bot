from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from config import MINI_APP_URL


def get_main_menu():
    """Create main menu keyboard with web app button"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="📚 Ilovaga kirish",
                    web_app=WebAppInfo(url=MINI_APP_URL)
                )
            ],
            [
                KeyboardButton(text="💳 Obuna narxlari"),
                KeyboardButton(text="☕ Buy me a coffee")
            ],
            [
                KeyboardButton(text="👥 Do'stlarni taklif qilish"),
                KeyboardButton(text="💬 Fikr-mulohaza")
            ],
            [
                KeyboardButton(text="🆔 Mening ID")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Harakatni tanlang..."
    )
    return keyboard
