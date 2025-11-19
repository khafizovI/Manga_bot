from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.filters import Command
from config import ADMINS

router = Router()

# State to track if user is in feedback mode
user_feedback_mode = set()


@router.message(F.text == "💬 Fikr-mulohaza")
async def feedback_button(message: Message):
    """Handle feedback button press"""
    user_feedback_mode.add(message.from_user.id)
    
    await message.answer(
        "📝 Xabaringizni yuboring, biz albatta ko'rib chiqamiz.\n\n"
        "Asosiy menyuga qaytish uchun /cancel buyrug'ini yuboring"
    )


@router.message(Command("cancel"))
async def cancel_feedback(message: Message):
    """Cancel feedback mode and return to main menu"""
    if message.from_user.id in user_feedback_mode:
        user_feedback_mode.discard(message.from_user.id)
        
        from keyboards import get_main_menu
        
        await message.answer(
            "❌ Bekor qilindi.\n"
            "Asosiy menyuga qaytdingiz.",
            reply_markup=get_main_menu()
        )
    else:
        # User wasn't in feedback mode, just show main menu
        from keyboards import get_main_menu
        
        await message.answer(
            "Asosiy menyu:",
            reply_markup=get_main_menu()
        )


@router.message(F.text.startswith("/") == False)
async def forward_to_admins(message: Message, bot: Bot):
    """Forward messages to admins only if user is in feedback mode"""
    # Check if user is in feedback mode
    if message.from_user.id not in user_feedback_mode:
        return  # Ignore messages if not in feedback mode
    
    # Remove user from feedback mode after first message
    user_feedback_mode.discard(message.from_user.id)
    
    user = message.from_user
    user_info = (
        f"📨 Foydalanuvchidan yangi xabar:\n"
        f"👤 Ism: {user.first_name} {user.last_name or ''}\n"
        f"🆔 ID: {user.id}\n"
        f"📧 Username: @{user.username or 'ko`rsatilmagan'}\n"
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
    
    from keyboards import get_main_menu
    
    if forwarded_count > 0:
        await message.answer(
            "✅ Xabaringiz administratorlarga yuborildi!\n"
            "Tez orada siz bilan bog'lanamiz.",
            reply_markup=get_main_menu()
        )
    else:
        await message.answer(
            "❌ Xabar yuborishda xatolik yuz berdi.\n"
            "Keyinroq urinib ko'ring.",
            reply_markup=get_main_menu()
        )
