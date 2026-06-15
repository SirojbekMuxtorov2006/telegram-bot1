from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: int
    telegram_id: int
    username: Optional[str]
    first_name: str
    language_code: Optional[str]
    created_at: datetime
    is_active: bool = True


@dataclass
class Message:
    id: int
    user_id: int
    role: str  # 'user' or 'assistant'
    content: str
    created_at: datetime


@dataclass
class RateLimit:
    user_id: int
    message_count: int
    window_start: datetime
