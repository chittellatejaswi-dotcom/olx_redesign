from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from app.domain import Ad, AdStatus, Category

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=5, max_length=100)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=2000)]
City = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class AdCreate(BaseModel):
    title: Title
    description: Description
    category: Category
    price: Decimal = Field(ge=1, le=100_000_000, max_digits=11, decimal_places=2)
    city: City


class AdResponse(BaseModel):
    id: str
    title: str
    description: str
    category: Category
    category_label: str
    price: Decimal
    city: str
    status: AdStatus
    seller_username: str
    seller_name: str
    image_url: str | None
    created_at: datetime

    @classmethod
    def from_ad(cls, ad: Ad) -> "AdResponse":
        return cls(
            id=ad.id,
            title=ad.title,
            description=ad.description,
            category=ad.category,
            category_label=ad.category.display_name,
            price=ad.price,
            city=ad.city,
            status=ad.status,
            seller_username=ad.seller_username,
            seller_name=ad.seller_name,
            image_url=f"/api/v1/ads/{ad.id}/image" if ad.image_uploaded else None,
            created_at=ad.created_at,
        )


class AdPage(BaseModel):
    items: list[AdResponse]
    total: int
    page: int
    size: int


class CategoryResponse(BaseModel):
    value: Category
    label: str
