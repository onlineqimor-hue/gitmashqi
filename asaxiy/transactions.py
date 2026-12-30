from sqlalchemy import select

from asaxiy.database import SessionLocal
from asaxiy.models import Category, Product
from asaxiy.schemas import ProductCreate


def create_category_with_products(name: str, items: list[ProductCreate]) -> list[int]:
    with SessionLocal.begin() as session:  # BEGIN
        category = Category(name=name)
        session.add(category)
        session.flush()  # category.id paydo bo'ladi

        products = [
            Product(category_id=category.id, **item.model_dump()) for item in items
        ]
        session.add_all(products)
        session.flush()
        return [product.id for product in products]
    # blokdan chiqishda COMMIT, xato bo'lsa ROLLBACK


def sell_products(order: dict[int, int]) -> None:
    """order = {mahsulot_id: miqdor}"""
    with SessionLocal.begin() as session:
        for product_id, quantity in sorted(order.items()):
            if quantity <= 0:
                raise ValueError("Miqdor musbat bo'lishi kerak")

            product = session.scalar(
                select(Product).where(Product.id == product_id).with_for_update()
            )
            if product is None:
                raise ValueError(f"{product_id}-mahsulot topilmadi")
            if product.stock < quantity:
                raise ValueError(f"{product.title}: omborda yetarli emas")

            product.stock -= quantity
            session.flush()