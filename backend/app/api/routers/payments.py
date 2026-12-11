from typing import Annotated

from fastapi import APIRouter, Path

from app.api.deps import ContainerDep, CurrentUser
from app.schemas.payment import OrdersResponse, PaymentRequest, PaymentResponse

router = APIRouter(tags=["payments"])

TransactionId = Annotated[str, Path(pattern=r"^TXN[A-Z0-9]{16}$")]


@router.post("/ads/{ad_id}/purchase")
def purchase(
    ad_id: str, body: PaymentRequest, container: ContainerDep, username: CurrentUser
) -> PaymentResponse:
    return PaymentResponse.from_payment(container.payments.purchase(ad_id, username, body))


@router.get("/payments/{transaction_id}")
def get_payment(
    transaction_id: TransactionId, container: ContainerDep, username: CurrentUser
) -> PaymentResponse:
    return PaymentResponse.from_payment(container.payments.get_for_user(transaction_id, username))


@router.get("/me/orders")
def my_orders(container: ContainerDep, username: CurrentUser) -> OrdersResponse:
    return OrdersResponse(
        purchases=[PaymentResponse.from_payment(p) for p in container.payments.purchases_of(username)],
        sales=[PaymentResponse.from_payment(p) for p in container.payments.sales_of(username)],
    )
