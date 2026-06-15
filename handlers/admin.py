import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from config import config
from database.models import User
from services.user_service import UserService

logger = logging.getLogger(__name__)
router = Router()


def is_admin(telegram_id: int) -> bool:
    return telegram_id == config.ADMIN_ID


@router.message(Command("admin_stats"))
async def cmd_admin_stats(message: Message, db_user: User, user_service: UserService) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Sizda bu buyruqqa ruxsat yo'q.")
        return

    stats = await user_service.get_admin_stats()
    await message.answer(
        f"📊 **Admin Statistika:**\n\n"
        f"👥 Jami foydalanuvchilar: {stats['total_users']}\n"
        f"💬 Bugungi xabarlar: {stats['messages_today']}\n"
        f"🔥 Faol foydalanuvchilar (7 kun): {stats['active_users_7d']}",
        parse_mode="Markdown",
    )


@router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, db_user: User, user_service: UserService) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Sizda bu buyruqqa ruxsat yo'q.")
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("❌ Foydalanish: /broadcast <xabar matni>")
        return

    broadcast_text = parts[1]
    user_ids = await user_service.get_all_user_ids()

    sent = 0
    failed = 0
    for telegram_id in user_ids:
        try:
            await message.bot.send_message(telegram_id, broadcast_text)
            sent += 1
        except Exception as e:
            logger.warning("Failed to send broadcast to %s: %s", telegram_id, e)
            failed += 1

    await message.answer(
        f"📢 **Broadcast tugadi:**\n\n"
        f"✅ Yuborildi: {sent}\n"
        f"❌ Xato: {failed}",
        parse_mode="Markdown",
    )
