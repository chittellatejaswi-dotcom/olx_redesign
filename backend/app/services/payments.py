from app.core.exceptions import ConflictError, ForbiddenError, MarketplaceError, NotFoundError
from app.domain import Payment, PaymentStatus, utcnow
from app.repositories.ads import AdRepository
from app.repositories.payments import PaymentRepository
from app.schemas.payment import PaymentRequest
from app.services.payment_gateway import MockPaymentGateway
from app.services.payment_validation import validate_payment

_ALREADY_SOLD = "Sorry, this item has already been sold."


class PaymentService:
    def __init__(
        self, ads: AdRepository, payments: PaymentRepository, gateway: MockPaymentGateway
    ) -> None:
        self._ads = ads
        self._payments = payments
        self._gateway = gateway

    def purchase(self, ad_id: str, buyer_username: str, request: PaymentRequest) -> Payment:
        errors = validate_payment(request)
        if errors:
            raise MarketplaceError(" ".join(errors))

        ad = self._ads.get(ad_id)
        if ad is None:
            raise NotFoundError("Ad not found")
        if ad.seller_username == buyer_username:
            raise MarketplaceError("You cannot buy your own ad.")
        if not ad.is_active:
            raise ConflictError(_ALREADY_SOLD)

        response = self._gateway.charge(request, ad.price)
        status = PaymentStatus.SUCCESS if response.approved else PaymentStatus.FAILED
        failure_reason = response.failure_reason

        if response.approved:
            try:
                self._ads.mark_sold(ad, buyer_username, utcnow())
            except ConflictError:
                # Lost the race to another buyer. A real gateway would void/refund the authorisation here.
                status = PaymentStatus.FAILED
                failure_reason = "Item was sold to another buyer. You have not been charged."

        payment = Payment(
            transaction_id=response.transaction_id,
            ad_id=ad.id,
            ad_title=ad.title,
            buyer_username=buyer_username,
            seller_username=ad.seller_username,
            amount=ad.price,
            method=request.method,
            masked_instrument=response.masked_instrument,
            status=status,
            failure_reason=failure_reason,
        )
        self._payments.save(payment)
        return payment

    def get_for_user(self, transaction_id: str, username: str) -> Payment:
        payment = self._payments.get(transaction_id)
        if payment is None:
            raise NotFoundError("Payment not found")
        if username not in (payment.buyer_username, payment.seller_username):
            raise ForbiddenError("Not allowed to view this payment.")
        return payment

    def purchases_of(self, username: str) -> list[Payment]:
        return self._payments.successful_by_buyer(username)

    def sales_of(self, username: str) -> list[Payment]:
        return self._payments.successful_by_seller(username)
