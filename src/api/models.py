"""Pydantic response models.

Validating every API response against a schema turns "the JSON looked roughly right"
into a hard contract test: an extra/renamed/missing field, or a type drift (price sent
as a string), fails the suite immediately instead of leaking downstream.
"""

from __future__ import annotations

from pydantic import BaseModel, Field, HttpUrl


class Rating(BaseModel):
    rate: float = Field(ge=0, le=5)
    count: int = Field(ge=0)


class Product(BaseModel):
    id: int
    title: str = Field(min_length=1)
    price: float = Field(ge=0)
    description: str
    category: str = Field(min_length=1)
    image: HttpUrl
    rating: Rating


class Cart(BaseModel):
    class Item(BaseModel):
        productId: int  # noqa: N815 — mirrors the external API's field name
        quantity: int = Field(ge=1)

    id: int
    userId: int  # noqa: N815 — mirrors the external API's field name
    date: str
    products: list[Item]


class AuthResponse(BaseModel):
    token: str = Field(min_length=10)
