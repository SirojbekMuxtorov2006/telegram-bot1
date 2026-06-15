import os
import pytest
import aiosqlite

os.environ.setdefault("TELEGRAM_BOT_TOKEN", "test")
os.environ.setdefault("ANTHROPIC_API_KEY", "test")
os.environ.setdefault("ADMIN_ID", "0")
os.environ.setdefault("MAX_MESSAGES_PER_HOUR", "5")
os.environ.setdefault("MAX_HISTORY_LENGTH", "10")

from database.db import init_db
from services.user_service import UserService

DB_PATH = ":memory:"


@pytest.fixture
async def service(tmp_path):
    db_file = str(tmp_path / "test.db")
    os.environ["DATABASE_PATH"] = db_file
    # Re-import config to pick up new DATABASE_PATH
    import importlib
    import config as cfg
    importlib.reload(cfg)
    await init_db()
    return UserService(db_file)


async def test_create_user(service):
    user = await service.get_or_create_user(
        telegram_id=123, username="testuser", first_name="Test", language_code="uz"
    )
    assert user.telegram_id == 123
    assert user.username == "testuser"


async def test_get_existing_user(service):
    await service.get_or_create_user(123, "u", "U", "en")
    user2 = await service.get_or_create_user(123, "u_new", "U", "en")
    assert user2.telegram_id == 123


async def test_save_and_get_history(service):
    user = await service.get_or_create_user(1, None, "A", "en")
    await service.save_message(user.id, "user", "Hello")
    await service.save_message(user.id, "assistant", "Hi there")
    history = await service.get_history(user.id)
    assert len(history) == 2
    assert history[0].role == "user"
    assert history[1].role == "assistant"


async def test_clear_history(service):
    user = await service.get_or_create_user(2, None, "B", "en")
    await service.save_message(user.id, "user", "msg")
    deleted = await service.clear_history(user.id)
    assert deleted == 1
    assert await service.get_history(user.id) == []


async def test_rate_limit_allows_first_message(service):
    user = await service.get_or_create_user(3, None, "C", "en")
    allowed, remaining = await service.check_rate_limit(user.id)
    assert allowed is True
    assert remaining == 4   # MAX_MESSAGES_PER_HOUR=5, used 1


async def test_rate_limit_blocks_after_max(service):
    user = await service.get_or_create_user(4, None, "D", "en")
    for _ in range(5):
        await service.check_rate_limit(user.id)
    allowed, _ = await service.check_rate_limit(user.id)
    assert allowed is False
