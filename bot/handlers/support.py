from aiogram import Router, F, Bot
from aiogram.types import Message
from config import ADMINS

router = Router()


@router.message(F.text == "💬 Обратная связь")
async def feedback_button(message: Message):
    """Handle feedback button press"""
    await message.answer(
        "📝 Отправьте ваше сообщение, и мы обязательно его рассмотрим.\n"
        "Вы можете отправить текст, фото или видео.\n\n"
        "Для возврата в главное меню используйте /start"
    )


@router.message(F.text.startswith("/") == False)
async def forward_to_admins(message: Message, bot: Bot):
    """Forward all non-command messages to admins"""
    user = message.from_user
    user_info = (
        f"📨 Новое сообщение от пользователя:\n"
        f"👤 Имя: {user.first_name} {user.last_name or ''}\n"
        f"🆔 ID: {user.id}\n"
        f"📧 Username: @{user.username or 'не указан'}\n"
        f"{'─' * 30}\n"
    )
    
    # Forward to all admins
    forwarded_count = 0
    for admin_id in ADMINS:
        try:
            await bot.send_message(admin_id, user_info)
            await message.forward(admin_id)
            forwarded_count += 1
        except Exception as e:
            print(f"Failed to forward message to admin {admin_id}: {e}")
    
    if forwarded_count > 0:
        await message.answer(
            "✅ Ваше сообщение отправлено администраторам!\n"
            "Мы свяжемся с вами в ближайшее время."
        )
    else:
        await message.answer(
            "❌ Произошла ошибка при отправке сообщения.\n"
            "Попробуйте позже."
        )
