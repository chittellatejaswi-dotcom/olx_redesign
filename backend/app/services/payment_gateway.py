import re
import uuid
from dataclasses import dataclass
from decimal import Decimal

from app.domain import PaymentMethod
from app.schemas.payment import PaymentRequest
from app.services.payment_validation import digits_only

DECLINED_CARD = "4000000000000002"
DECLINED_UPI = "fail@upi"


@dataclass(frozen=True)
class GatewayResponse:
    approved: bool
    transaction_id: str
    masked_instrument: str
    failure_reason: str | None


class MockPaymentGateway:
    """Simulated sandbox gateway. Swap for a real provider (Razorpay, Stripe, ...) in production.

    Test instruments: card 4000 0000 0000 0002 and UPI "fail@upi" are always declined.
    """

    def charge(self, request: PaymentRequest, amount: Decimal) -> GatewayResponse:  # noqa: ARG002
        transaction_id = "TXN" + uuid.uuid4().hex[:16].upper()

        if request.method == PaymentMethod.CARD:
            digits = digits_only(request.card_number.get_secret_value() if request.card_number else "")
            masked = f"{_card_brand(digits)} **** {digits[-4:]}"
            if digits == DECLINED_CARD:
                return GatewayResponse(False, transaction_id, masked, "Card declined by the issuing bank.")
            return GatewayResponse(True, transaction_id, masked, None)

        upi = (request.upi_id or "").strip().lower()
        masked = f"UPI {_mask_upi(upi)}"
        if upi == DECLINED_UPI:
            return GatewayResponse(False, transaction_id, masked, "UPI request was declined.")
        return GatewayResponse(True, transaction_id, masked, None)


def _card_brand(digits: str) -> str:
    if digits.startswith("4"):
        return "VISA"
    if re.match(r"^(5[1-5]|2[2-7])", digits):
        return "MASTERCARD"
    if re.match(r"^(60|65|81|82)", digits):
        return "RUPAY"
    if re.match(r"^3[47]", digits):
        return "AMEX"
    return "CARD"


def _mask_upi(upi: str) -> str:
    name, _, handle = upi.partition("@")
    visible = name[:1] if len(name) <= 2 else name[:2]
    return f"{visible}***@{handle}"
