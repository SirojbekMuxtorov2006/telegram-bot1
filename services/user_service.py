import logging
from datetime import datetime, timedelta
from typing import Optional

import aiosqlite

from config import config
from database.models import User, Message

logger = logging.getLogger(__name__)


class UserService:
    """Handles all user-related database operations."""

    def __init__(self, db_path: str):
        self.db_path = db_path

    async def get_or_create_user(
        self,
        telegram_id: int,
        username: Optional[str],
        first_name: str,
        language_code: Optional[str],
    ) -> User:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
            ) as cursor:
                row = await cursor.fetchone()

            if row:
                return User(
                    id=row["id"],
                    telegram_id=row["telegram_id"],
                    username=row["username"],
                    first_name=row["first_name"],
                    language_code=row["language_code"],
                    created_at=datetime.fromisoformat(row["created_at"]),
                    is_active=bool(row["is_active"]),
                )

            async with db.execute(
                """INSERT INTO users (telegram_id, username, first_name, language_code)
                   VALUES (?, ?, ?, ?)""",
                (telegram_id, username, first_name, language_code),
            ) as cursor:
                user_id = cursor.lastrowid
            await db.commit()

            return User(
                id=user_id,
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                language_code=language_code,
                created_at=datetime.now(),
                is_active=True,
            )

    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM users WHERE telegram_id = ?", (telegram_id,)
            ) as cursor:
                row = await cursor.fetchone()

            if not row:
                return None
            return User(
                id=row["id"],
                telegram_id=row["telegram_id"],
                username=row["username"],
                first_name=row["first_name"],
                language_code=row["language_code"],
                created_at=datetime.fromisoformat(row["created_at"]),
                is_active=bool(row["is_active"]),
            )

    async def save_message(self, user_id: int, role: str, content: str) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)",
                (user_id, role, content),
            )
            await db.commit()

    async def get_history(self, user_id: int, limit: int = None) -> list[Message]:
        limit = limit or config.MAX_HISTORY_LENGTH
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                """SELECT * FROM (
                       SELECT * FROM messages WHERE user_id = ?
                       ORDER BY created_at DESC LIMIT ?
                   ) ORDER BY created_at ASC""",
                (user_id, limit),
            ) as cursor:
                rows = await cursor.fetchall()

        return [
            Message(
                id=row["id"],
                user_id=row["user_id"],
                role=row["role"],
                content=row["content"],
                created_at=datetime.fromisoformat(row["created_at"]),
            )
            for row in rows
        ]

    async def clear_history(self, user_id: int) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "DELETE FROM messages WHERE user_id = ?", (user_id,)
            ) as cursor:
                deleted = cursor.rowcount
            await db.commit()
        return deleted

    async def check_rate_limit(self, user_id: int) -> tuple[bool, int]:
        """Returns (is_allowed, messages_remaining)."""
        now = datetime.now()
        window_start = now - timedelta(hours=1)

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute(
                "SELECT * FROM rate_limits WHERE user_id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()

            if not row:
                await db.execute(
                    "INSERT INTO rate_limits (user_id, message_count, window_start) VALUES (?, 1, ?)",
                    (user_id, now.isoformat()),
                )
                await db.commit()
                return True, config.MAX_MESSAGES_PER_HOUR - 1

            stored_window = datetime.fromisoformat(row["window_start"])
            if stored_window < window_start:
                await db.execute(
                    "UPDATE rate_limits SET message_count = 1, window_start = ? WHERE user_id = ?",
                    (now.isoformat(), user_id),
                )
                await db.commit()
                return True, config.MAX_MESSAGES_PER_HOUR - 1

            count = row["message_count"]
            if count >= config.MAX_MESSAGES_PER_HOUR:
                reset_at = stored_window + timedelta(hours=1)
                minutes_left = int((reset_at - now).total_seconds() / 60) + 1
                return False, minutes_left

            await db.execute(
                "UPDATE rate_limits SET message_count = message_count + 1 WHERE user_id = ?",
                (user_id,),
            )
            await db.commit()
            return True, config.MAX_MESSAGES_PER_HOUR - count - 1

    async def get_user_stats(self, user_id: int) -> dict:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row

            async with db.execute(
                "SELECT COUNT(*) as total FROM messages WHERE user_id = ? AND role = 'user'",
                (user_id,),
            ) as cursor:
                row = await cursor.fetchone()
                total_messages = row["total"]

            async with db.execute(
                "SELECT created_at FROM users WHERE id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                member_since = row["created_at"] if row else "Unknown"

            async with db.execute(
                "SELECT message_count, window_start FROM rate_limits WHERE user_id = ?",
                (user_id,),
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    window_start = datetime.fromisoformat(row["window_start"])
                    if window_start > datetime.now() - timedelta(hours=1):
                        used_this_hour = row["message_count"]
                    else:
                        used_this_hour = 0
                else:
                    used_this_hour = 0

        return {
            "total_messages": total_messages,
            "member_since": member_since,
            "remaining_this_hour": config.MAX_MESSAGES_PER_HOUR - used_this_hour,
        }

    async def get_all_user_ids(self) -> list[int]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT telegram_id FROM users WHERE is_active = 1"
            ) as cursor:
                rows = await cursor.fetchall()
        return [row[0] for row in rows]

    async def get_admin_stats(self) -> dict:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row

            async with db.execute("SELECT COUNT(*) as total FROM users") as cursor:
                row = await cursor.fetchone()
                total_users = row["total"]

            async with db.execute(
                "SELECT COUNT(*) as total FROM messages WHERE DATE(created_at) = DATE('now') AND role = 'user'"
            ) as cursor:
                row = await cursor.fetchone()
                messages_today = row["total"]

            async with db.execute(
                """SELECT COUNT(DISTINCT user_id) as active FROM messages
                   WHERE created_at >= datetime('now', '-7 days')"""
            ) as cursor:
                row = await cursor.fetchone()
                active_users = row["active"]

        return {
            "total_users": total_users,
            "messages_today": messages_today,
            "active_users_7d": active_users,
        }
