from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


def utcnow() -> datetime:
    return datetime.now(UTC)


class Category(StrEnum):
    MOBILES = "MOBILES"
    CARS = "CARS"
    BIKES = "BIKES"
    ELECTRONICS = "ELECTRONICS"
    FURNITURE = "FURNITURE"
    FASHION = "FASHION"
    PROPERTIES = "PROPERTIES"
    BOOKS_SPORTS = "BOOKS_SPORTS"
    OTHERS = "OTHERS"

    @property
    def display_name(self) -> str:
        return _CATEGORY_NAMES[self]


_CATEGORY_NAMES = {
    Category.MOBILES: "Mobiles",
    Category.CARS: "Cars",
    Category.BIKES: "Bikes",
    Category.ELECTRONICS: "Electronics & Appliances",
    Category.FURNITURE: "Furniture",
    Category.FASHION: "Fashion",
    Category.PROPERTIES: "Properties",
    Category.BOOKS_SPORTS: "Books, Sports & Hobbies",
    Category.OTHERS: "Others",
}


class AdStatus(StrEnum):
    ACTIVE = "ACTIVE"
    SOLD = "SOLD"


class PaymentMethod(StrEnum):
    CARD = "CARD"
    UPI = "UPI"


class PaymentStatus(StrEnum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class User(BaseModel):
    username: str
    password_hash: str
    full_name: str
    email: str | None = None
    phone: str | None = None
    city: str | None = None
    created_at: datetime = Field(default_factory=utcnow)


class Ad(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: str
    title: str
    description: str
    category: Category
    price: Decimal
    city: str
    status: AdStatus = AdStatus.ACTIVE
    seller_username: str
    seller_name: str
    buyer_username: str | None = None
    image_uploaded: bool = False
    created_at: datetime = Field(default_factory=utcnow)
    sold_at: datetime | None = None

    # Optimistic-concurrency tokens of the stored document; None for unsaved ads.
    seq_no: int | None = Field(default=None, exclude=True)
    primary_term: int | None = Field(default=None, exclude=True)

    @property
    def is_active(self) -> bool:
        return self.status == AdStatus.ACTIVE

    def embedding_text(self) -> str:
        return f"{self.title}. {self.category.display_name}. {self.city}. {self.description}"


class Payment(BaseModel):
    transaction_id: str
    ad_id: str
    ad_title: str
    buyer_username: str
    seller_username: str
    amount: Decimal
    method: PaymentMethod
    # Masked only (e.g. "VISA **** 1111"); full card number and CVV are never persisted.
    masked_instrument: str
    status: PaymentStatus
    failure_reason: str | None = None
    created_at: datetime = Field(default_factory=utcnow)

    @property
    def is_successful(self) -> bool:
        return self.status == PaymentStatus.SUCCESS
