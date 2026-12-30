from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from asaxiy.crud import (
    create_product,
    delete_product,
    get_or_create_category,
    get_products,
    update_product,
)
from asaxiy.schemas import CategoryCreate, ProductCreate, ProductUpdate

MENU = """
--- CRUD LAB ---
1. Qo'shish (Create)
2. Ko'rish (Read)
3. O'zgartirish (Update)
4. O'chirish (Delete)
0. Chiqish
"""


def add() -> None:
    category = CategoryCreate(name=input("Kategoriya: ").strip())
    category_id = get_or_create_category(category)
    data = ProductCreate.model_validate(
        {
            "category_id": category_id,
            "title": input("Nomi: ").strip(),
            "price": input("Narxi: ").strip(),
            "stock": input("Soni: ").strip(),
        }
    )
    print(f"Qo'shildi, id = {create_product(data)}")


def show() -> None:
    rows = get_products()
    if not rows:
        print("Mahsulot yo'q")
    for row in rows:
        print(*row, sep=" | ")


def edit() -> None:
    product_id = int(input("ID: "))
    print("O'zgarmaydigan maydonda Enter bosing")
    values = {
        "title": input("Yangi nomi: ").strip(),
        "price": input("Yangi narxi: ").strip(),
        "stock": input("Yangi soni: ").strip(),
    }
    changes = {key: value for key, value in values.items() if value}
    ok = update_product(product_id, ProductUpdate.model_validate(changes))
    print("Yangilandi" if ok else "Bunday ID topilmadi")


def remove() -> None:
    product_id = int(input("ID: "))
    ok = delete_product(product_id)
    print("O'chirildi" if ok else "Bunday ID topilmadi")


def main() -> None:
    actions = {"1": add, "2": show, "3": edit, "4": remove}
    while True:
        print(MENU)
        choice = input("Tanlang: ").strip()
        if choice == "0":
            break
        action = actions.get(choice)
        if action is None:
            print("Noto'g'ri tanlov")
            continue
        try:
            action()
        except ValidationError as error:
            print(f"Kiritishda xato: {error}")
        except ValueError:
            print("ID butun son bo'lishi kerak")
        except SQLAlchemyError as error:
            print(f"Baza xatosi: {error}")


if __name__ == "__main__":
    main()