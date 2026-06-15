import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    ADMIN_ID: int = int(os.getenv("ADMIN_ID", "0"))
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "./data/bot.db")
    MAX_MESSAGES_PER_HOUR: int = int(os.getenv("MAX_MESSAGES_PER_HOUR", "20"))
    MAX_HISTORY_LENGTH: int = int(os.getenv("MAX_HISTORY_LENGTH", "20"))

    SYSTEM_PROMPT: str = (
        "You are a helpful multilingual assistant. Detect the user's language "
        "automatically and always respond in the same language they write in "
        "(Uzbek, Russian, or English). Be concise, friendly, and accurate. "
        "Format responses with markdown when helpful."
    )


config = Config()
