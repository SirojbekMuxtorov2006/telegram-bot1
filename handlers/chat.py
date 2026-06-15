import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.models import User
from services.claude_service import ClaudeService
from services.user_service import UserService
from utils.helpers import split_text

logger = logging.getLogger(__name__)
router = Router()

ERROR_MESSAGE = (
    "😔 Hozir xizmat vaqtincha ishlamayapti, biroz kutib qayta urinib ko'ring 🙏\n\n"
    "The service is temporarily unavailable. Please try again in a moment 🙏"
)


@router.message()
async def handle_message(
    message: Message,
    db_user: User,
    user_service: UserService,
    claude_service: ClaudeService,
) -> None:
    if not message.text:
        await message.answer("📎 Faqat matnli xabarlarni qabul qilaman.")
        return

    await message.bot.send_chat_action(message.chat.id, "typing")

    history = await user_service.get_history(db_user.id)

    response_text = await claude_service.get_response(message.text, history)

    if response_text is None:
        await message.answer(ERROR_MESSAGE)
        return

    await user_service.save_message(db_user.id, "user", message.text)
    await user_service.save_message(db_user.id, "assistant", response_text)

    chunks = split_text(response_text)
    for chunk in chunks:
        try:
            await message.answer(chunk, parse_mode="Markdown")
        except Exception:
            # Fallback: send without markdown if parsing fails
            await message.answer(chunk)
