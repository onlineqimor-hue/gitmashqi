"""Telegram interfeysi uchun qisqa DB o‘qishlari va telefon yordamchilari."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..crud import create_customer
from ..models import Category, Customer, Product
from ..schemas import CustomerCreate


def normalize_phone(raw: str) -> str:
    digits = "".join(char for char in raw if char.isdigit())
    if len(digits) < 7:
        raise ValueError("Telefon raqami juda qisqa")
    return f"+{digits}"


def find_customer_by_phone(engine, phone: str) -> int | None:
    with Session(engine) as session:
        return session.scalar(select(Customer.id).where(Customer.phone == phone))


def add_customer(engine, data: CustomerCreate) -> int:
    with Session(engine) as session:
        try:
            return create_customer(session, data).id
        except IntegrityError:
            session.rollback()
            existing_id = find_customer_by_phone(engine, data.phone)
            if existing_id is None:
                raise
            return existing_id


def get_categories(engine) -> list[tuple]:
    with Session(engine) as session:
        categories = session.scalars(select(Category).order_by(Category.name))
        return [(c.id, c.name) for c in categories]


def get_products(engine, category_id: int) -> list[tuple]:
    with Session(engine) as session:
        products = session.scalars(
            select(Product).where(Product.category_id == category_id).order_by(Product.id)
        )
        return [(p.id, p.title, p.price, p.stock) for p in products]


def get_product(engine, product_id: int) -> tuple | None:
    with Session(engine) as session:
        product = session.get(Product, product_id)
        if product is None:
            return None
        return product.title, product.price, product.stock


def get_cart_summary(engine, cart: dict[str, int]) -> tuple:
    lines: list[str] = []
    total = 0
    for product_id, quantity in cart.items():
        product = get_product(engine, int(product_id))
        if product is None:
            lines.append(f"#{product_id}: mahsulot topilmadi")
            continue
        name, price, _ = product
        lines.append(f"{name} — {quantity} × {price:,} = {quantity * price:,} so‘m")
        total += quantity * price
    return lines, total