from decimal import Decimal

from opensearchpy import NotFoundError as OSNotFoundError
from opensearchpy import OpenSearch

from app.core.config import Settings
from app.domain import Payment


class PaymentRepository:
    def __init__(self, client: OpenSearch, settings: Settings) -> None:
        self._client = client
        self._index = settings.index_name("payments")

    def save(self, payment: Payment) -> None:
        self._client.index(
            index=self._index,
            id=payment.transaction_id,
            body=payment.model_dump(mode="json"),
            refresh="wait_for",
        )

    def get(self, transaction_id: str) -> Payment | None:
        try:
            hit = self._client.get(index=self._index, id=transaction_id)
        except OSNotFoundError:
            return None
        return self._to_payment(hit["_source"])

    def successful_by_buyer(self, username: str) -> list[Payment]:
        return self._successful_by("buyer_username", username)

    def successful_by_seller(self, username: str) -> list[Payment]:
        return self._successful_by("seller_username", username)

    def _successful_by(self, field: str, username: str) -> list[Payment]:
        result = self._client.search(
            index=self._index,
            body={
                "query": {
                    "bool": {
                        "filter": [{"term": {field: username}}, {"term": {"status": "SUCCESS"}}]
                    }
                },
                "sort": [{"created_at": "desc"}],
                "size": 200,
            },
        )
        return [self._to_payment(hit["_source"]) for hit in result["hits"]["hits"]]

    @staticmethod
    def _to_payment(source: dict) -> Payment:
        return Payment(**{**source, "amount": Decimal(str(source["amount"]))})
