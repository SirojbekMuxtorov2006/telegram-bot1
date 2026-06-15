import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import Message

from services.user_service import UserService

logger = logging.getLogger(__name__)


class ThrottlingMiddleware(BaseMiddleware):
    """Rate-limiting middleware: max N messages per user per hour."""

    def __init__(self, user_service: UserService):
        self.user_service = user_service

    async def __call__(
        self,
        handler: Callable[[Message, dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: dict[str, Any],
    ) -> Any:
        user = data.get("db_user")
        if user is None:
            return await handler(event, data)

        is_allowed, value = await self.user_service.check_rate_limit(user.id)
        if not is_allowed:
            await event.answer(
                f"⏳ Soatlik limit tugadi. {value} daqiqadan so'ng qayta urinib ko'ring.\n\n"
                f"⏳ Hourly limit reached. Try again in {value} minutes."
            )
            return

        return await handler(event, data)
