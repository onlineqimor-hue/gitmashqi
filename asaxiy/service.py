from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Customer, Order, OrderItem, Product
from .schemas import OrderCreate


def create_order(engine, request: OrderCreate) -> Order:
    with Session(engine, expire_on_commit=False) as session:
        with session.begin():
            if session.get(Customer, request.user_id) is None:
                raise ValueError("Mijoz topilmadi")

            quantities = {item.product_id: item.quantity for item in request.items}
            if len(quantities) != len(request.items):
                raise ValueError("Bir mahsulot savatda ikki marta yozilgan")

            products = []
            for product_id in sorted(quantities):
                product = session.scalar(
                    select(Product).where(Product.id == product_id).with_for_update()
                )
                if product is None:
                    raise ValueError(f"Mahsulot topilmadi: {product_id}")
                if product.stock < quantities[product_id]:
                    raise ValueError(f"Omborda yetarli emas: {product.title}")
                products.append(product)

            order = Order(customer_id=request.user_id, total=Decimal("0"))
            session.add(order)
            session.flush()

            for product in products:
                quantity = quantities[product.id]
                product.stock -= quantity
                order.total += product.price * quantity
                session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=quantity,
                        price=product.price,
                    )
                )
        return order