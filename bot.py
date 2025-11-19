import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN
from handlers import start, admin, payment, subscription, feedback, manga_list, referral_admin, donate


async def main():
    """Main function to start the bot"""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize default admins in database
    from services.admin_service import admin_service
    try:
        await admin_service.initialize_default_admins()
        logging.info("Default admins initialized")
    except Exception as e:
        logging.error(f"Error initializing admins: {e}")
    
    # Initialize bot and dispatcher
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    # Initialize dispatcher with FSM storage
    from aiogram.fsm.storage.memory import MemoryStorage
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Register routers
    dp.include_router(start.router)
    dp.include_router(manga_list.router)  # Manga list for users
    dp.include_router(donate.router)  # Donation flow
    dp.include_router(admin.router)
    dp.include_router(referral_admin.router)  # Referral admin commands
    dp.include_router(payment.router)  # Must be before feedback to catch admin replies
    dp.include_router(subscription.router)
    dp.include_router(feedback.router)  # Must be last to catch all messages
    
    # Start polling
    logging.info("Bot started successfully!")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Bot stopped by user")
