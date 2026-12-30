"""Kontakt va yangi mijozni FSM orqali ro‘yxatdan o‘tkazish."""

import asyncio
import logging

from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove
from pydantic import ValidationError

from .data import add_customer, find_customer_by_phone, normalize_phone
from .ui import show_menu
from ..schemas import CustomerCreate

logger = logging.getLogger(__name__)


class Registration(StatesGroup):
    contact = State()
    name = State()
    address = State()


def register_registration_handlers(router: Router, engine) -> None:
    @router.message(CommandStart())
    async def start(message: Message, state: FSMContext) -> None:
        if message.chat.type != ChatType.PRIVATE:
            await message.answer("Botdan shaxsiy chatda foydalaning.")
            return
        await state.clear()
        await state.set_state(Registration.contact)
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="📱 O‘z telefonimni ulashish", request_contact=True)]],
            resize_keyboard=True,
            one_time_keyboard=True,
        )
        await message.answer("Boshlash uchun o‘z kontaktingizni ulashing.", reply_markup=keyboard)

    @router.message(Registration.contact, F.contact)
    async def receive_contact(message: Message, state: FSMContext) -> None:
        if not message.from_user or message.contact.user_id != message.from_user.id:
            await message.answer("Faqat o‘z kontaktingizni Telegram tugmasi bilan yuboring.")
            return
        try:
            phone = normalize_phone(message.contact.phone_number)
        except ValueError as exc:
            await message.answer(str(exc))
            return
        customer_id = await asyncio.to_thread(find_customer_by_phone, engine, phone)
        if customer_id is not None:
            await state.update_data(customer_id=customer_id, cart={})
            await state.set_state(None)
            await message.answer("Xush kelibsiz!", reply_markup=ReplyKeyboardRemove())
            await show_menu(message)
            return
        await state.update_data(phone=phone)
        await state.set_state(Registration.name)
        await message.answer(
            "Ism va familiyangizni yozing. Masalan: Ali Valiyev", reply_markup=ReplyKeyboardRemove()
        )

    @router.message(Registration.contact)
    async def contact_required(message: Message) -> None:
        await message.answer("Pastdagi tugma orqali o‘z kontaktingizni yuboring.")

    @router.message(Registration.name, F.text)
    async def receive_name(message: Message, state: FSMContext) -> None:
        parts = message.text.strip().split(maxsplit=1)
        if len(parts) != 2 or min(map(len, parts)) < 2:
            await message.answer("Ism va familiyani alohida yozing. Masalan: Ali Valiyev")
            return
        await state.update_data(first_name=parts[0], last_name=parts[1])
        await state.set_state(Registration.address)
        await message.answer("Yetkazish manzilini yozing.")

    @router.message(Registration.address, F.text)
    async def receive_address(message: Message, state: FSMContext) -> None:
        data = await state.get_data()
        try:
            customer_data = CustomerCreate(
                first_name=data["first_name"],
                last_name=data["last_name"],
                phone=data["phone"],
                address=message.text.strip(),
            )
        except (ValidationError, KeyError):
            await message.answer("Manzilni aniqroq yozing.")
            return
        try:
            customer_id = await asyncio.to_thread(add_customer, engine, customer_data)
        except Exception:
            logger.exception("Mijozni ro‘yxatdan o‘tkazish xatosi")
            await message.answer("Ro‘yxatdan o‘tishda xato bo‘ldi. Keyinroq qayta urinib ko‘ring.")
            return
        await state.update_data(customer_id=customer_id, cart={})
        await state.set_state(None)
        await message.answer("Ro‘yxatdan o‘tdingiz!")
        await show_menu(message)

    @router.message(Command("menu"))
    async def menu(message: Message, state: FSMContext) -> None:
        data = await state.get_data()
        if data.get("customer_id") is None:
            await message.answer("Avval /start orqali ro‘yxatdan o‘ting.")
            return
        await show_menu(message)