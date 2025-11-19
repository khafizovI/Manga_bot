from aiogram import Router, F
from aiogram.types import Message, LabeledPrice, PreCheckoutQuery
from aiogram.types.input_file import FSInputFile
from config import BOT_TOKEN, BACKEND_URL
import os

router = Router()

# Payment provider token (get from @BotFather)
PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN", "")


@router.message(F.text == "⭐ Подписка / Донат")
async def subscription_menu(message: Message):
    """Show subscription options"""
    text = (
        "⭐ <b>Подписка на Manga Bot</b>\n\n"
        "💎 <b>Преимущества подписки:</b>\n"
        "• Полный доступ ко всем главам\n"
        "• Чтение без рекламы\n"
        "• Ранний доступ к новым главам\n"
        "• Поддержка проекта\n\n"
        "💰 <b>Цена:</b> 299₽ / месяц\n\n"
        "🎁 <b>Реферальная программа:</b>\n"
        "Пригласите 5 друзей → получите +30 дней бесплатно!\n\n"
        "Для оплаты используйте кнопку ниже:"
    )
    
    if not PAYMENT_TOKEN:
        await message.answer(
            "⭐ Система оплаты пока не активирована.\n"
            "Функция будет доступна позже.\n\n"
            "🔔 Мы обязательно уведомим вас, когда она станет доступна!"
        )
        return
    
    # Create invoice
    await message.answer_invoice(
        title="Подписка Manga Bot",
        description="Подписка на 30 дней с полным доступом ко всем главам",
        payload="subscribe_30days",
        provider_token=PAYMENT_TOKEN,
        currency="RUB",
        prices=[
            LabeledPrice(label="Подписка на 30 дней", amount=29900)  # amount in kopecks
        ],
        start_parameter="subscribe",
        photo_url="https://via.placeholder.com/400x200.png?text=Manga+Bot+Premium",
        photo_width=400,
        photo_height=200,
    )


@router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    """Handle pre-checkout query"""
    await pre_checkout_query.answer(ok=True)


@router.message(F.successful_payment)
async def process_successful_payment(message: Message):
    """Handle successful payment"""
    import httpx
    
    # Call backend API to confirm payment
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{BACKEND_URL}/payment/confirm",
                json={
                    "tg_id": message.from_user.id,
                    "amount": message.successful_payment.total_amount // 100,
                    "payment_type": "subscribe"
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                await message.answer(
                    f"✅ <b>Оплата успешно принята!</b>\n\n"
                    f"Ваша подписка активна до: {data.get('subscription_until', 'N/A')}\n\n"
                    f"Спасибо за поддержку! 💚"
                )
            else:
                await message.answer(
                    "✅ Оплата получена, но произошла ошибка при активации подписки.\n"
                    "Обратитесь в поддержку."
                )
        except Exception as e:
            print(f"Payment confirmation error: {e}")
            await message.answer(
                "✅ Оплата получена, но произошла ошибка при активации подписки.\n"
                "Обратитесь в поддержку."
            )
