from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from keyboards import get_main_menu
from database.services import DatabaseService
from services.referral_service import referral_service

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command"""
    # Remove user from feedback mode if they were in it
    from handlers.feedback import user_feedback_mode
    user_feedback_mode.discard(message.from_user.id)
    
    # Check if user already exists in database (before processing referral)
    existing_user = await DatabaseService.get_user_by_tg_id(message.from_user.id)
    is_new_user = existing_user is None
    
    # Check if this is a referral (format: /start ref_123456789)
    referrer_id = None
    if message.text and len(message.text.split()) > 1:
        args = message.text.split()[1]
        if args.startswith('ref_'):
            try:
                referrer_id = int(args.replace('ref_', ''))
            except ValueError:
                pass
    
    # Only process referral for NEW users
    if is_new_user and referrer_id:
        # Validate referral first
        is_valid, validation_msg = await referral_service.record_referral(referrer_id, message.from_user.id)
        
        if is_valid:
            # Register new user with referral
            user = await DatabaseService.get_or_create_user(
                tg_id=message.from_user.id,
                username=message.from_user.username,
                referred_by=referrer_id
            )
            
            # Notify referrer about new signup
            try:
                await message.bot.send_message(
                    referrer_id,
                    f"👥 <b>Yangi do'st qo'shildi!</b>\n\n"
                    f"@{message.from_user.username or 'Foydalanuvchi'} sizning havolangiz orqali botga qo'shildi!\n\n"
                    f"💡 Agar ular obuna sotib olsalar, siz mukofot olishingiz mumkin.\n"
                    f"Har 2 ta to'lovchi do'st = 1 oylik obuna BEPUL!"
                )
            except Exception as e:
                print(f"Could not notify referrer: {e}")  # Referrer might have blocked the bot
        else:
            # Invalid referral, just register user without referral
            user = await DatabaseService.get_or_create_user(
                tg_id=message.from_user.id,
                username=message.from_user.username,
                referred_by=None
            )
    else:
        # Existing user or no referral - just register/update without referral processing
        user = await DatabaseService.get_or_create_user(
            tg_id=message.from_user.id,
            username=message.from_user.username,
            referred_by=None  # Don't process referral for existing users
        )
    
    # Check subscription status
    has_subscription = await DatabaseService.has_active_subscription(message.from_user.id)
    subscription_info = ""
    if has_subscription:
        expiry = await DatabaseService.get_subscription_expiry(message.from_user.id)
        subscription_info = f"\n\n✅ Sizning obunangiz faol!\n📅 Tugash sanasi: {expiry.strftime('%Y-%m-%d')}"
    
    welcome_text = (
        f"👋 Xush kelibsiz, {message.from_user.first_name}!\n\n"
        f"Bu bot manga o'qish uchun mo'ljallangan.\n"
        f"Quyidagi menyudan harakatni tanlang:{subscription_info}"
    )
    
    await message.answer(
        text=welcome_text,
        reply_markup=get_main_menu()
    )


@router.message(F.text == "🆔 Mening ID")
async def show_user_id(message: Message):
    """Show user's Telegram ID and subscription status"""
    # Get user stats
    stats = await DatabaseService.get_user_stats(message.from_user.id)
    
    # Format subscription info
    if stats.get("has_active_subscription"):
        subscription_text = f"✅ Faol\n📅 Tugash: {stats['subscription_until'].strftime('%Y-%m-%d %H:%M')}"
    else:
        subscription_text = "❌ Yo'q"
    
    await message.answer(
        f"🆔 <b>Sizning ma'lumotlaringiz:</b>\n\n"
        f"<code>{message.from_user.id}</code>\n\n"
        f"💳 <b>Obuna:</b> {subscription_text}\n"
        f"📅 <b>Ro'yxatdan o'tgan:</b> {stats['created_at'].strftime('%Y-%m-%d')}"
    )


@router.message(F.text == "👥 Do'stlarni taklif qilish")
async def show_referral_info(message: Message):
    """Show referral link and statistics"""
    from config import BOT_USERNAME
    
    # Get referral stats
    stats = await referral_service.get_referral_stats(message.from_user.id)
    
    # Generate referral link
    referral_link = f"https://t.me/{BOT_USERNAME}?start=ref_{message.from_user.id}"
    
    # Calculate progress to next reward
    progress = stats['paying_referrals'] % referral_service.PURCHASES_REQUIRED
    progress_bar = "🟢" * progress + "⚪" * (referral_service.PURCHASES_REQUIRED - progress)
    
    text = (
        f"👥 <b>Do'stlarni taklif qilish</b>\n\n"
        f"📊 <b>Sizning statistikangiz:</b>\n"
        f"• Jami taklif: {stats['total_referrals']} ta\n\n"
        f"🎁 <b>Keyingi mukofot:</b>\n"
        f"{progress_bar}\n"
        f"Yana {stats['next_reward_in']} ta to'lovchi do'st kerak!\n\n"
        f"💡 <b>Qanday ishlaydi?</b>\n"
        f"• Har 2 ta to'lovchi do'stingiz uchun 1 oylik obuna BEPUL!\n"
        f"• Do'stlaringiz botga qo'shilishi va obuna sotib olishi kerak\n"
        f"• Mukofot avtomatik beriladi\n\n"
        f"🔗 <b>Sizning havolangiz:</b>\n"
        f"<code>{referral_link}</code>\n\n"
        f"<i>Havolani nusxalash uchun ustiga bosing</i>"
    )
    
    await message.answer(text)
