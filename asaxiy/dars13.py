from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from asaxiy.crud import (
    create_product,
    delete_product,
    get_or_create_category,
    get_products,
    update_product,
)
from asaxiy.schemas import CategoryCreate, ProductCreate, ProductUpdate


def find_by_id(product_id: int):
    return next((row for row in get_products() if row[0] == product_id), None)


def main() -> None:
    # 2. Qo'shish (qayta ishga tushirilsa, ikkinchi nusxa yaratilmaydi)
    category_id = get_or_create_category(CategoryCreate(name="Kanselyariya"))
    product_id = next(
        (row[0] for row in get_products() if row[1] == "Rangli qalam"), None
    )
    if product_id is None:
        product_id = create_product(
            ProductCreate(
                category_id=category_id,
                title="Rangli qalam",
                price=18000,
                stock=10,
            )
        )
    print("ID:", product_id)

    # 3. Topib ko'rsatish va faqat narxni yangilash
    print("Oldin:", find_by_id(product_id))
    input("DBeaver'da tekshiring, keyin Enter bosing...")
    update_product(product_id, ProductUpdate(price=20000))
    print("Keyin:", find_by_id(product_id))
    input("DBeaver'da F5 bosing, keyin Enter bosing...")

    # 5. Alohida sinov mahsuloti
    test_id = create_product(
        ProductCreate(
            category_id=category_id, title="Sinov mahsuloti", price=1000, stock=1
        )
    )
    print("Sinov mahsuloti yaratildi, ID:", test_id)
    delete_product(test_id)
    print("O'chirildi:", find_by_id(test_id) is None)

    # Narx 0 bo'lsa nima bo'ladi
    try:
        bad_id = create_product(
            ProductCreate(
                category_id=category_id, title="Xato narx", price=0, stock=1
            )
        )
    except ValidationError as error:
        print("Pydantic xatosi:", error)
    except IntegrityError as error:
        print("Baza xatosi:", error.orig)
    else:
        print("Diqqat: narx 0 qabul qilindi, yozuv o'chirildi")
        delete_product(bad_id)

    print("Yakuniy:", find_by_id(product_id))


if __name__ == "__main__":
    main()