from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, SecretStr

from app.domain import Payment, PaymentMethod, PaymentStatus


class PaymentRequest(BaseModel):
    """Raw checkout input. Format rules live in PaymentValidator so messages stay user-friendly."""

    method: PaymentMethod = PaymentMethod.CARD
    card_holder: str | None = None
    card_number: SecretStr | None = None
    expiry: str | None = None
    cvv: SecretStr | None = None
    upi_id: str | None = None


class PaymentResponse(BaseModel):
    transaction_id: str
    ad_id: str
    ad_title: str
    buyer_username: str
    seller_username: str
    amount: Decimal
    method: PaymentMethod
    masked_instrument: str
    status: PaymentStatus
    failure_reason: str | None
    created_at: datetime

    @classmethod
    def from_payment(cls, payment: Payment) -> "PaymentResponse":
        return cls(**payment.model_dump(mode="python"))


class OrdersResponse(BaseModel):
    purchases: list[PaymentResponse]
    sales: list[PaymentResponse]
