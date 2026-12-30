"""Telegram tugmalari va callback IDni ajratish."""

from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder


def menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="📚 Kategoriyalar", callback_data="categories")
    builder.button(text="🛒 Savat", callback_data="cart")
    builder.adjust(2)
    return builder.as_markup()


async def show_menu(message: Message) -> None:
    await message.answer("Asaxiy o‘quv do‘koni: bo‘limni tanlang.", reply_markup=menu_keyboard())


def parse_callback_id(data: str | None) -> int | None:
    try:
        value = int((data or "").split(":", 1)[1])
    except (IndexError, ValueError):
        return None
    return value if value > 0 else None