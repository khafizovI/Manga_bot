from aiogram import Router, F
from aiogram.types import Message

router = Router()


@router.message(F.text == "⭐ Obuna / Donat")
async def subscription_button(message: Message):
    """Handle subscription/donation button press"""
    await message.answer(
        "⭐ To'lov tizimi hali faollashtirilmagan.\n"
        "Funksiya keyinroq mavjud bo'ladi.\n\n"
        "🔔 U mavjud bo'lganda sizga albatta xabar beramiz!"
    )
