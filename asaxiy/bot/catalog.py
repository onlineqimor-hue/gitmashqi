"""Kategoriya va mahsulot callbacklari hamda savatga qo‘shish."""

import asyncio

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .data import get_categories, get_product, get_products
from .ui import menu_keyboard, parse_callback_id


def register_catalog_handlers(router: Router, engine) -> None:
    @router.callback_query(F.data == "categories")
    async def show_categories(callback: CallbackQuery, state: FSMContext) -> None:
        await callback.answer()
        if (await state.get_data()).get("customer_id") is None:
            await callback.message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
            return
        categories = await asyncio.to_thread(get_categories, engine)
        if not categories:
            await callback.message.answer(
                "Hozircha kategoriya yo‘q. Avval katalogga mahsulot qo‘shing."
            )
            return
        builder = InlineKeyboardBuilder()
        for category_id, name in categories:
            builder.button(text=name, callback_data=f"cat:{category_id}")
        builder.adjust(1)
        await callback.message.answer("Kategoriyani tanlang:", reply_markup=builder.as_markup())

    @router.callback_query(F.data.startswith("cat:"))
    async def show_products(callback: CallbackQuery, state: FSMContext) -> None:
        await callback.answer()
        if (await state.get_data()).get("customer_id") is None:
            await callback.message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
            return
        category_id = parse_callback_id(callback.data)
        if category_id is None:
            await callback.message.answer("Kategoriya topilmadi.")
            return
        products = await asyncio.to_thread(get_products, engine, category_id)
        if not products:
            await callback.message.answer("Bu kategoriyada mahsulot yo‘q.")
            return
        builder = InlineKeyboardBuilder()
        for product_id, name, price, stock in products:
            builder.button(
                text=f"{name} — {price:,} so‘m ({stock} dona)",
                callback_data=f"prod:{product_id}",
            )
        builder.adjust(1)
        await callback.message.answer("Mahsulotni tanlang:", reply_markup=builder.as_markup())

    @router.callback_query(F.data.startswith("prod:"))
    async def show_product(callback: CallbackQuery, state: FSMContext) -> None:
        await callback.answer()
        if (await state.get_data()).get("customer_id") is None:
            await callback.message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
            return
        product_id = parse_callback_id(callback.data)
        if product_id is None:
            await callback.message.answer("Mahsulot topilmadi.")
            return
        product = await asyncio.to_thread(get_product, engine, product_id)
        if product is None:
            await callback.message.answer("Mahsulot topilmadi.")
            return
        name, price, stock = product
        builder = InlineKeyboardBuilder()
        if stock > 0:
            builder.button(text="➕ 1 dona savatga", callback_data=f"add:{product_id}")
        builder.button(text="🛒 Savat", callback_data="cart")
        builder.adjust(1)
        await callback.message.answer(
            f"{name}\nNarxi: {price:,} so‘m\nOmborda: {stock} dona",
            reply_markup=builder.as_markup(),
        )

    @router.callback_query(F.data.startswith("add:"))
    async def add_to_cart(callback: CallbackQuery, state: FSMContext) -> None:
        await callback.answer()
        data = await state.get_data()
        if data.get("customer_id") is None:
            await callback.message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
            return
        product_id = parse_callback_id(callback.data)
        if product_id is None:
            await callback.message.answer("Mahsulot topilmadi.")
            return
        product = await asyncio.to_thread(get_product, engine, product_id)
        if product is None:
            await callback.message.answer("Mahsulot topilmadi.")
            return
        name, _, stock = product
        cart = dict(data.get("cart", {}))
        key = str(product_id)
        quantity = cart.get(key, 0) + 1
        if quantity > stock:
            await callback.message.answer("Omborda buncha mahsulot yo‘q.")
            return
        cart[key] = quantity
        await state.update_data(cart=cart)
        await callback.message.answer(
            f"{name}: savatda {quantity} dona.", reply_markup=menu_keyboard()
        )