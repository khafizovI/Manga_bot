from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import ADMIN_GROUP_ID, ADMINS
import config
import re
import random
from database.services import DatabaseService
from backend.models import PaymentType

router = Router()


class PaymentStates(StatesGroup):
    """Payment states"""
    waiting_for_payment_screenshot = State()
    waiting_for_payment_proof = State()


@router.message(F.text == "💳 Obuna narxlari")
async def show_subscription_prices(message: Message, state: FSMContext):
    """Show subscription prices and payment info"""
    
    # Randomly select a card (50/50 chance)
    cards = [
        {
            'number': config.PAYMENT_CARD_NUMBER,
            'owner': config.PAYMENT_CARD_OWNER,
            'id': 1
        },
        {
            'number': config.PAYMENT_CARD_NUMBER_2,
            'owner': config.PAYMENT_CARD_OWNER_2,
            'id': 2
        }
    ]
    
    selected_card = random.choice(cards)
    
    # Save selected card to state for verification
    await state.update_data(selected_card_id=selected_card['id'])
    
    await message.answer(
        "💳 <b>Obuna narxlari</b>\n\n"
        f"📅 1 oylik obuna: <b>{config.MONTHLY_PRICE} so'm</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "💰 <b>To'lov ma'lumotlari:</b>\n\n"
        f"💳 Karta raqami:\n"
        f"<code>{selected_card['number']}</code>\n\n"
        f"👤 Karta egasi:\n"
        f"<b>{selected_card['owner']}</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📸 <b>To'lov qilish:</b>\n"
        "1️⃣ Yuqoridagi karta raqamiga pul o'tkazing\n"
        "2️⃣ To'lov chekini (screenshot) yuboring\n"
        "3️⃣ Admin tasdiqlashini kuting\n\n"
        "⏰ Odatda 5-10 daqiqa ichida tasdiqlanadi.\n\n"
        "❗️ <i>Endi to'lov chekini (rasmini) yuboring:</i>",
        reply_markup=get_main_menu()
    )
    
    await state.set_state(PaymentStates.waiting_for_payment_proof)


@router.message(F.text == "💳 Obuna sotib olish")
async def subscribe_payment(message: Message, state: FSMContext):
    """Show payment information for subscription with random card selection"""
    
    # Randomly select a card (50/50 chance)
    cards = [
        {
            'number': config.PAYMENT_CARD_NUMBER,
            'owner': config.PAYMENT_CARD_OWNER,
            'id': 1
        },
        {
            'number': config.PAYMENT_CARD_NUMBER_2,
            'owner': config.PAYMENT_CARD_OWNER_2,
            'id': 2
        }
    ]
    
    selected_card = random.choice(cards)
    
    # Save selected card to state for verification
    await state.update_data(selected_card_id=selected_card['id'])
    
    await message.answer(
        "💳 <b>Oylik obuna sotib olish</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "💰 <b>To'lov ma'lumotlari:</b>\n\n"
        f"💳 Karta raqami:\n"
        f"<code>{selected_card['number']}</code>\n\n"
        f"👤 Karta egasi:\n"
        f"<b>{selected_card['owner']}</b>\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💵 Narx: <b>{config.MONTHLY_PRICE} so'm</b>\n"
        f"⏰ Muddat: <b>30 kun</b>\n\n"
        "📝 <b>To'lov qilish tartibi:</b>\n"
        "1. Yuqoridagi karta raqamiga pul o'tkazing\n"
        "2. To'lov chekini yuboring\n"
        "3. Tasdiqlangandan so'ng obuna faollashadi\n\n"
        "⚠️ <i>To'lov chekini aniq va tushunarli qilib yuboring</i>",
        reply_markup=get_main_menu()
    )
    
    await state.set_state(PaymentStates.waiting_for_payment_proof)
    await message.answer(
        "📸 To'lov chekini yuboring:",
        reply_markup=get_main_menu()
    )


@router.message(PaymentStates.waiting_for_payment_proof, F.photo)
async def process_payment_screenshot(message: Message, state: FSMContext, bot: Bot):
    """Process payment screenshot and forward to admin group"""
    user = message.from_user
    
    # Ensure user exists in database
    await DatabaseService.get_or_create_user(user.id, user.username)
    
    # Get selected card info from state
    data = await state.get_data()
    selected_card_id = data.get('selected_card_id', 1)
    
    if selected_card_id == 1:
        card_info = f"💳 Karta: {config.PAYMENT_CARD_NUMBER} ({config.PAYMENT_CARD_OWNER})"
    else:
        card_info = f"💳 Karta: {config.PAYMENT_CARD_NUMBER_2} ({config.PAYMENT_CARD_OWNER_2})"
    
    # Check subscription status
    has_subscription = await DatabaseService.has_active_subscription(user.id)
    subscription_info = ""
    if has_subscription:
        expiry = await DatabaseService.get_subscription_expiry(user.id)
        subscription_info = f"⚠️ Foydalanuvchi allaqachon obunaga ega: {expiry.strftime('%Y-%m-%d %H:%M')}\n\n"
    
    # User info for admins
    user_info = (
        "💳 <b>Yangi to'lov cheki!</b>\n\n"
        f"👤 Ism: {user.first_name} {user.last_name or ''}\n"
        f"🆔 User ID: <code>{user.id}</code>\n"
        f"📱 Username: @{user.username or 'mavjud emas'}\n\n"
        f"{subscription_info}"
        f"💰 Summa: {config.MONTHLY_PRICE} so'm\n"
        f"📅 Obuna muddati: 1 oy\n"
        f"{card_info}\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "👇 To'lov cheki quyida:"
    )
    
    # Send to admin group
    try:
        # Send user info and photo together
        sent_message = await bot.send_photo(
            chat_id=ADMIN_GROUP_ID,
            photo=message.photo[-1].file_id,
            caption=user_info
        )
        
        # Confirm to user
        await state.clear()
        await message.answer(
            "✅ <b>To'lov cheki yuborildi!</b>\n\n"
            "Adminlar tez orada tekshirib, obunangizni faollashtiradi.\n"
            "⏰ Odatda 5-10 daqiqa ichida.\n\n"
            "📞 Agar savollaringiz bo'lsa, '💬 Fikr-mulohaza' tugmasini bosing.",
            reply_markup=get_main_menu()
        )
        
    except Exception as e:
        print(f"Error forwarding to admin group: {e}")
        await message.answer(
            "❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.\n"
            "Yoki '💬 Fikr-mulohaza' orqali admin bilan bog'laning."
        )


@router.message(PaymentStates.waiting_for_payment_screenshot)
async def invalid_payment_screenshot(message: Message):
    """Handle non-photo messages in payment state"""
    await message.answer(
        "❌ Iltimos, to'lov chekining <b>rasmini</b> yuboring.\n\n"
        "📸 Screenshot yoki rasm formatida bo'lishi kerak.\n\n"
        "Bekor qilish uchun: /start"
    )


@router.message(F.reply_to_message)
async def admin_reply_to_user(message: Message, bot: Bot):
    """Handle admin replies in the group - forward to user"""
    print(f"🔍 Reply detected in chat: {message.chat.id}")
    print(f"🔍 Admin group ID: {ADMIN_GROUP_ID}")
    
    # Only process if in admin group
    if message.chat.id != ADMIN_GROUP_ID:
        print(f"❌ Not admin group. Chat ID: {message.chat.id}, Expected: {ADMIN_GROUP_ID}")
        return
    
    print(f"✅ In admin group!")
    
    # Check if sender is admin
    if message.from_user.id not in ADMINS:
        print(f"❌ Not admin. User ID: {message.from_user.id}")
        return
    
    print(f"✅ Sender is admin!")
    
    # Check if replying to bot's message
    if not message.reply_to_message.from_user.is_bot:
        print(f"❌ Not replying to bot message")
        return
    
    print(f"✅ Replying to bot!")
    
    # Extract user ID from the replied message caption
    if message.reply_to_message.caption:
        print(f"📝 Caption: {message.reply_to_message.caption}")
        # Try to find User ID (HTML tags are stripped by Telegram)
        match = re.search(r'User ID:\s*(\d+)', message.reply_to_message.caption)
        if match:
            user_id = int(match.group(1))
            print(f"✅ Found user ID: {user_id}")
            
            try:
                # Forward admin's reply to the user (just the message, no extra text)
                
                # If admin sent a photo/document, forward it
                if message.photo:
                    await bot.send_photo(
                        chat_id=user_id,
                        photo=message.photo[-1].file_id,
                        caption=message.caption
                    )
                elif message.document:
                    await bot.send_document(
                        chat_id=user_id,
                        document=message.document.file_id,
                        caption=message.caption
                    )
                else:
                    await bot.send_message(user_id, message.text)
                
                print(f"✅ Message sent to user {user_id}")
                
                # Confirm to admin
                await message.reply("✅ Javob foydalanuvchiga yuborildi!")
                
            except Exception as e:
                await message.reply(f"❌ Xatolik: {e}")
                print(f"❌ Error sending reply to user: {e}")
        else:
            print(f"❌ No User ID found in caption")
    else:
        print(f"❌ No caption in replied message")


# Import get_main_menu at the end to avoid circular import
from keyboards import get_main_menu
