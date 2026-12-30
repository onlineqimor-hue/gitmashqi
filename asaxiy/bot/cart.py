"""Vaqtinchalik savat va buyurtma servisiga ulanish."""

import asyncio
import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from pydantic import ValidationError

from .data import get_cart_summary
from .ui import menu_keyboard
from ..schemas import OrderCreate, OrderItemCreate
from ..service import create_order

logger = logging.getLogger(__name__)


def register_cart_handlers(router: Router, engine) -> None:
    @router.callback_query(F.data == "cart")
    async def show_cart(callback: CallbackQuery, state: FSMContext) -> None:
        await callback.answer()
        cart = (await state.get_data()).get("cart", {})
        if not cart:
            await callback.message.answer("Savat bo‘sh.", reply_markup=menu_keyboard())
            return
        lines, total = await asyncio.to_thread(get_cart_summary, engine, cart)
        builder = InlineKeyboardBuilder()
        builder.button(text="✅ Buyurtma berish", callback_data="checkout")
        builder.button(text="🗑 Savatni tozalash", callback_data="clear_cart")
        builder.adjust(1)
        await callback.message.answer(
            "Savat:\n"
            + "\n".join(lines)
            + f"\nTaxminiy jami: {total:,} so‘m\nYakuniy narx buyurtmada DBdan olinadi.",
            reply_markup=builder.as_markup(),
        )

    @router.callback_query(F.data == "clear_cart")
    async def clear_cart(callback: CallbackQuery, state: FSMContext) -> None:
        await callback.answer()
        await state.update_data(cart={})
        await callback.message.answer("Savat tozalandi.", reply_markup=menu_keyboard())

    @router.callback_query(F.data == "checkout")
    async def checkout(callback: CallbackQuery, state: FSMContext) -> None:
        await callback.answer()
        data = await state.get_data()
        if data.get("customer_id") is None:
            await callback.message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
            return
        cart = data.get("cart", {})
        if not cart:
            await callback.message.answer("Savat bo‘sh.")
            return
        try:
            request = OrderCreate(
                user_id=data["customer_id"],
                items=[
                    OrderItemCreate(product_id=int(product_id), quantity=quantity)
                    for product_id, quantity in cart.items()
                ],
            )
            order = await asyncio.to_thread(create_order, engine, request)
        except (ValidationError, ValueError) as exc:
            await callback.message.answer(f"Buyurtma bajarilmadi: {exc}")
            return
        except Exception:
            logger.exception("Buyurtmani yaratish xatosi")
            await callback.message.answer("Buyurtmani saqlashda xato bo‘ldi. Qayta tekshiring.")
            return
        await state.update_data(cart={})
        await callback.message.answer(
            f"Buyurtma #{order.id} qabul qilindi.\nJami: {order.total:,} so‘m.",
            reply_markup=menu_keyboard(),
        )