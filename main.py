import asyncio
import traceback
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import ErrorEvent
from admin import admin_router
from config import BOT_TOKEN
from database import init_db
from handlers_user import user_router
from handlers_world import world_router
from logger import game_log
from scheduler import palace_war_scheduler


async def on_global_error(event: ErrorEvent):
    tb = traceback.format_exc().splitlines()[-1] if traceback.format_exc() else str(event.exception)
    game_log.error(f"HANDLER_EXCEPTION | err={event.exception} | detail={tb}")
    return True


async def main():
    game_log.info("BOT_STARTING | Initializing database and routers...")
    init_db()

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.errors.register(on_global_error)

    dp.include_router(admin_router)
    dp.include_router(user_router)
    dp.include_router(world_router)

    scheduler_task = asyncio.create_task(palace_war_scheduler(bot))

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        game_log.info("BOT_RUNNING | Polling started successfully!")
        await dp.start_polling(bot)
    except Exception as e:
        game_log.critical(f"BOT_CRASH | {e}")
    finally:
        scheduler_task.cancel()
        game_log.info("BOT_STOPPED | Shutdown complete.")


if __name__ == "__main__":
    asyncio.run(main())
