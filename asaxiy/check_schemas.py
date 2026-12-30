from pydantic import BaseModel, ValidationError

from asaxiy.schemas import (
    CategoryCreate,
    OrderCreate,
    ProductCreate,
    ProductUpdate,
    UserCreate,
)

PRODUCT = {"category_id": 1, "title": "Daftar", "price": 6000, "stock": 3}

# (test nomi, model, ma'lumot, to'g'ri bo'lishi kerakmi)
CASES: list[tuple[str, type[BaseModel], dict, bool]] = [
    ("to'g'ri kategoriya", CategoryCreate, {"name": "Daftarlar"}, True),
    ("bo'sh kategoriya nomi", CategoryCreate, {"name": "   "}, False),
    ("to'g'ri mahsulot", ProductCreate, PRODUCT, True),
    ("manfiy narx", ProductCreate, {**PRODUCT, "price": -1}, False),
    ("manfiy qoldiq", ProductCreate, {**PRODUCT, "stock": -5}, False),
    ("noma'lum maydon", ProductCreate, {**PRODUCT, "color": "qizil"}, False),
    ("faqat narxni yangilash", ProductUpdate, {"price": 7000}, True),
    ("nomni None qilish", ProductUpdate, {"title": None}, False),
    (
        "to'g'ri mijoz",
        UserCreate,
        {"full_name": "Ali Valiyev", "phone": "+998901234567"},
        True,
    ),
    (
        "noto'g'ri telefon",
        UserCreate,
        {"full_name": "Ali Valiyev", "phone": "12345"},
        False,
    ),
    (
        "to'g'ri buyurtma",
        OrderCreate,
        {"user_id": 1, "items": [{"product_id": 1, "quantity": 2}]},
        True,
    ),
    ("bo'sh buyurtma", OrderCreate, {"user_id": 1, "items": []}, False),
]


def main() -> None:
    failed = 0

    for name, model, data, should_pass in CASES:
        try:
            model(**data)
            passed, details = True, ""
        except ValidationError as error:
            first = error.errors()[0]
            passed, details = False, f"{first['loc']}: {first['msg']}"

        ok = passed == should_pass
        failed += not ok
        print("OK  " if ok else "XATO", name, details)

    print(f"\nJami: {len(CASES)}, muvaffaqiyatsiz: {failed}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
