import asyncio
import logging
import sys
from typing import Any, Awaitable, Callable

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import TelegramObject, Message

from config import config
from database.db import init_db
from database.models import User
from handlers import start, chat, admin
from middlewares.throttling import ThrottlingMiddleware
from services.claude_service import ClaudeService
from services.user_service import UserService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


class UserResolutionMiddleware:
    """Resolve and inject db_user, user_service, and claude_service into handler data."""

    def __init__(self, user_service: UserService, claude_service: ClaudeService):
        self.user_service = user_service
        self.claude_service = claude_service

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        data["user_service"] = self.user_service
        data["claude_service"] = self.claude_service

        if isinstance(event, Message) and event.from_user:
            tg_user = event.from_user
            db_user = await self.user_service.get_or_create_user(
                telegram_id=tg_user.id,
                username=tg_user.username,
                first_name=tg_user.first_name or "User",
                language_code=tg_user.language_code,
            )
            data["db_user"] = db_user
        elif hasattr(event, "from_user") and event.from_user:
            tg_user = event.from_user
            db_user = await self.user_service.get_or_create_user(
                telegram_id=tg_user.id,
                username=tg_user.username,
                first_name=tg_user.first_name or "User",
                language_code=tg_user.language_code,
            )
            data["db_user"] = db_user

        return await handler(event, data)


async def main() -> None:
    if not config.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not set. Check your .env file.")
        sys.exit(1)
    if not config.ANTHROPIC_API_KEY:
        logger.error("ANTHROPIC_API_KEY is not set. Check your .env file.")
        sys.exit(1)

    await init_db()

    user_service = UserService(config.DATABASE_PATH)
    claude_service = ClaudeService()

    bot = Bot(
        token=config.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    resolution_middleware = UserResolutionMiddleware(user_service, claude_service)
    dp.message.outer_middleware(resolution_middleware)
    dp.callback_query.outer_middleware(resolution_middleware)

    throttling_middleware = ThrottlingMiddleware(user_service)
    dp.message.middleware(throttling_middleware)

    dp.include_router(start.router)
    dp.include_router(admin.router)
    dp.include_router(chat.router)

    logger.info("Bot is starting...")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()
        logger.info("Bot stopped.")


if __name__ == "__main__":
    asyncio.run(main())
