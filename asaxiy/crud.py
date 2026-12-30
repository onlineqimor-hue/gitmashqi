from pytest import Session
from sqlalchemy import select

from asaxiy.database import SessionLocal
from asaxiy.models import Category, Product,Customer
from asaxiy.schemas import CategoryCreate, ProductCreate, ProductUpdate,CustomerCreate




# CREATE
def get_or_create_category(data: CategoryCreate) -> int:
    with SessionLocal.begin() as session:
        category = session.scalar(select(Category).where(Category.name == data.name))
        if category is None:
            category = Category(**data.model_dump(exclude={"description"}))
            session.add(category)
            session.flush()
        return category.id

def create_product(data: ProductCreate) -> int:
    with SessionLocal.begin() as session:
        product = Product(**data.model_dump(exclude={"description"}))
        session.add(product)
        session.flush()
        return product.id


# READ
def get_products() -> list[tuple[int, str, str, int]]:
    with SessionLocal() as session:
        stmt = select(Product).order_by(Product.id)
        return [(p.id, p.title, str(p.price), p.stock) for p in session.scalars(stmt)]


# UPDATE
def update_product(product_id: int, data: ProductUpdate) -> bool:
    with SessionLocal.begin() as session:
        product = session.get(Product, product_id)
        if product is None:
            return False
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        return True


# DELETE
def delete_product(product_id: int) -> bool:
    with SessionLocal.begin() as session:
        product = session.get(Product, product_id)
        if product is None:
            return False
        session.delete(product)
        return True


if __name__ == "__main__":
    category_id = get_or_create_category(CategoryCreate(name="Daftarlar"))
    product_id = create_product(
        ProductCreate(
            category_id=category_id, title="Test daftar", price=6000, stock=10
        )
    )
    update_product(product_id, ProductUpdate(price=6500))
    for row in get_products():
        print(*row)
    delete_product(product_id)
    print("Test mahsulot o'chirildi.")


def create_customer(session: Session, data: CustomerCreate) -> Customer:
    customer = Customer(**data.model_dump())
    session.add(customer)
    session.commit()
    session.refresh(customer)
    return customer
