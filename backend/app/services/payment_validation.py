import re
from datetime import UTC, datetime

from app.domain import PaymentMethod
from app.schemas.payment import PaymentRequest

_EXPIRY = re.compile(r"^(0[1-9]|1[0-2])/(\d{2})$")
_CVV = re.compile(r"^\d{3,4}$")
_UPI = re.compile(r"^[a-zA-Z0-9._-]{2,64}@[a-zA-Z]{2,32}$")
_CARD_NUMBER = re.compile(r"^\d{13,19}$")


def digits_only(value: str | None) -> str:
    return re.sub(r"[\s-]", "", value or "")


def passes_luhn(digits: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(digits)):
        n = int(char)
        if index % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def validate_payment(request: PaymentRequest, now: datetime | None = None) -> list[str]:
    """Return user-facing validation messages; an empty list means the input is acceptable."""
    if request.method == PaymentMethod.UPI:
        if not _UPI.match((request.upi_id or "").strip()):
            return ["Enter a valid UPI ID (e.g. name@okbank)."]
        return []

    errors: list[str] = []
    holder = (request.card_holder or "").strip()
    if not holder or len(holder) > 60:
        errors.append("Enter the name on the card.")

    digits = digits_only(request.card_number.get_secret_value() if request.card_number else "")
    if not _CARD_NUMBER.match(digits) or not passes_luhn(digits):
        errors.append("Enter a valid card number.")

    expiry = _EXPIRY.match((request.expiry or "").strip())
    if not expiry:
        errors.append("Enter expiry as MM/YY.")
    else:
        current = now or datetime.now(UTC)
        if (2000 + int(expiry.group(2)), int(expiry.group(1))) < (current.year, current.month):
            errors.append("The card has expired.")

    cvv = request.cvv.get_secret_value().strip() if request.cvv else ""
    if not _CVV.match(cvv):
        errors.append("Enter a valid CVV.")
    return errors
