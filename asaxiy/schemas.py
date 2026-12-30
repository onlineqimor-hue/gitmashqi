from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class InputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class CategoryCreate(InputModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class ProductCreate(InputModel):
    category_id: int = Field(gt=0)
    title: str = Field(min_length=2, max_length=255)
    description: str | None = None
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    stock: int = Field(default=0, ge=0)


class ProductUpdate(InputModel):
    title: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    stock: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def required_fields_not_null(self):
        for field in ("title", "price", "stock"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class UserCreate(InputModel):
    full_name: str = Field(min_length=2, max_length=150)
    phone: str = Field(pattern=r"^\+998\d{9}$")


class OrderItemCreate(InputModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderCreate(InputModel):
    user_id: int = Field(gt=0)
    items: list[OrderItemCreate] = Field(min_length=1)

class CustomerCreate(InputModel):
    first_name: str = Field(min_length=2, max_length=100)
    last_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=7, max_length=20)
    address: str = Field(min_length=3, max_length=255)