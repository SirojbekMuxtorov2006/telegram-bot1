import logging

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database.models import User
from services.user_service import UserService
from utils.helpers import format_datetime

logger = logging.getLogger(__name__)
router = Router()


def main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🤖 Ask AI", callback_data="ask_ai"),
            InlineKeyboardButton(text="📊 My Stats", callback_data="my_stats"),
        ],
        [
            InlineKeyboardButton(text="🗑 Clear History", callback_data="clear_history"),
            InlineKeyboardButton(text="⚙️ Settings", callback_data="settings"),
        ],
    ])


def confirm_clear_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Yes, clear", callback_data="confirm_clear"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="cancel_clear"),
        ]
    ])


@router.message(CommandStart())
async def cmd_start(message: Message, db_user: User) -> None:
    await message.answer(
        f"👋 Salom, {db_user.first_name}!\n\n"
        "Men sizning shaxsiy AI yordamchingizman. Quyidagilarga yordam bera olaman:\n\n"
        "🌍 **Ko'p tilli** — O'zbek, Rus va Ingliz tillarida suhbatlashaman\n"
        "💬 **Suhbat xotirasi** — So'nggi 20 xabaringizni eslab qolaman\n"
        "⚡ **Tez javob** — Claude AI orqali aniq va foydali javoblar\n\n"
        "Boshlash uchun menga xabar yuboring yoki quyidagi tugmalardan birini tanlang:",
        reply_markup=main_keyboard(),
        parse_mode="Markdown",
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "📚 **Buyruqlar ro'yxati:**\n\n"
        "/start — Botni ishga tushirish\n"
        "/help — Ushbu yordam xabari\n"
        "/stats — Statistikangizni ko'rish\n"
        "/clear — Suhbat tarixini tozalash\n\n"
        "Har qanday savolni shunchaki yozing, men javob beraman! 🤖",
        parse_mode="Markdown",
    )


@router.message(Command("stats"))
async def cmd_stats(message: Message, db_user: User, user_service: UserService) -> None:
    stats = await user_service.get_user_stats(db_user.id)
    await message.answer(
        f"📊 **Sizning statistikangiz:**\n\n"
        f"💬 Jami xabarlar: {stats['total_messages']}\n"
        f"📅 A'zo bo'lgan sana: {format_datetime(str(stats['member_since']))}\n"
        f"⏳ Bu soatda qolgan xabarlar: {stats['remaining_this_hour']}/{__import__('config').config.MAX_MESSAGES_PER_HOUR}",
        parse_mode="Markdown",
    )


@router.message(Command("clear"))
async def cmd_clear(message: Message) -> None:
    await message.answer(
        "🗑 Haqiqatan ham suhbat tarixini tozalamoqchimisiz?\n"
        "Bu amalni bekor qilib bo'lmaydi.",
        reply_markup=confirm_clear_keyboard(),
    )


@router.callback_query(F.data == "ask_ai")
async def cb_ask_ai(callback: CallbackQuery) -> None:
    await callback.message.answer("💬 Savolingizni yozing, men javob beraman!")
    await callback.answer()


@router.callback_query(F.data == "my_stats")
async def cb_my_stats(callback: CallbackQuery, db_user: User, user_service: UserService) -> None:
    stats = await user_service.get_user_stats(db_user.id)
    await callback.message.answer(
        f"📊 **Sizning statistikangiz:**\n\n"
        f"💬 Jami xabarlar: {stats['total_messages']}\n"
        f"📅 A'zo bo'lgan sana: {format_datetime(str(stats['member_since']))}\n"
        f"⏳ Bu soatda qolgan xabarlar: {stats['remaining_this_hour']}/{__import__('config').config.MAX_MESSAGES_PER_HOUR}",
        parse_mode="Markdown",
    )
    await callback.answer()


@router.callback_query(F.data == "clear_history")
async def cb_clear_history(callback: CallbackQuery) -> None:
    await callback.message.answer(
        "🗑 Haqiqatan ham suhbat tarixini tozalamoqchimisiz?\n"
        "Bu amalni bekor qilib bo'lmaydi.",
        reply_markup=confirm_clear_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "confirm_clear")
async def cb_confirm_clear(callback: CallbackQuery, db_user: User, user_service: UserService) -> None:
    deleted = await user_service.clear_history(db_user.id)
    await callback.message.edit_text(
        f"✅ Suhbat tarixi tozalandi! ({deleted} ta xabar o'chirildi)"
    )
    await callback.answer()


@router.callback_query(F.data == "cancel_clear")
async def cb_cancel_clear(callback: CallbackQuery) -> None:
    await callback.message.edit_text("❌ Bekor qilindi. Suhbat tarixi saqlab qolindi.")
    await callback.answer()


@router.callback_query(F.data == "settings")
async def cb_settings(callback: CallbackQuery) -> None:
    await callback.message.answer(
        "⚙️ **Sozlamalar:**\n\n"
        "Hozircha sozlamalar mavjud emas.\n"
        "Kelajakda til tanlash va boshqa imkoniyatlar qo'shiladi.",
        parse_mode="Markdown",
    )
    await callback.answer()
