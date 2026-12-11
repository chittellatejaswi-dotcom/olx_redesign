from datetime import datetime
from decimal import Decimal

from opensearchpy import NotFoundError as OSNotFoundError
from opensearchpy import OpenSearch
from opensearchpy.exceptions import ConflictError as OSConflictError

from app.core.config import Settings
from app.core.exceptions import ConflictError
from app.domain import Ad, Category


class AdRepository:
    def __init__(self, client: OpenSearch, settings: Settings) -> None:
        self._client = client
        self._index = settings.index_name("ads")

    def save(self, ad: Ad, embedding: list[float]) -> None:
        document = ad.model_dump(mode="json")
        document["embedding"] = embedding
        self._client.index(index=self._index, id=ad.id, body=document, refresh="wait_for")

    def get(self, ad_id: str) -> Ad | None:
        try:
            hit = self._client.get(index=self._index, id=ad_id) 
        except OSNotFoundError:
            return None
        return self._to_ad(hit["_source"], hit["_seq_no"], hit["_primary_term"]) 

    def delete(self, ad_id: str) -> None:
        self._client.delete(index=self._index, id=ad_id, refresh="wait_for", ignore=[404])

    def mark_sold(self, ad: Ad, buyer_username: str, sold_at: datetime) -> None:
        """Flip the ad to SOLD only if nobody changed it since it was read (optimistic locking)."""
        if ad.seq_no is None or ad.primary_term is None:
            raise ValueError("Ad must be loaded from the store before it can be marked sold")
        body = {
            "doc": {
                "status": "SOLD",
                "buyer_username": buyer_username,
                "sold_at": sold_at.isoformat(),
            }
        }
        try:
            self._client.update(
                index=self._index,
                id=ad.id,
                body=body,
                if_seq_no=ad.seq_no,
                if_primary_term=ad.primary_term,
                refresh="wait_for",
            )
        except OSConflictError as exc:
            raise ConflictError("Sorry, this item has already been sold.") from exc

    def list_active(
        self, category: Category | None, page: int, size: int
    ) -> tuple[list[Ad], int]:
        filters = self._filters(category=category)
        result = self._client.search(
            index=self._index,
            body={
                "query": {"bool": {"filter": filters}},
                "sort": [{"created_at": "desc"}, {"id": "desc"}],
                "from": page * size,
                "size": size,
                "track_total_hits": True,
                "_source": {"excludes": ["embedding"]},
            },
        )
        return self._ads(result), result["hits"]["total"]["value"]

    def list_by_seller(self, username: str) -> list[Ad]:
        result = self._client.search(
            index=self._index,
            body={
                "query": {"term": {"seller_username": username}},
                "sort": [{"created_at": "desc"}, {"id": "desc"}],
                "size": 200,
                "_source": {"excludes": ["embedding"]},
            },
        )
        return self._ads(result)

    def search_lexical(
        self,
        text: str,
        size: int,
        category: Category | None = None,
        city: str | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
    ) -> list[Ad]:
        filters = self._filters(category, city, min_price, max_price)
        result = self._client.search(
            index=self._index,
            body={
                "query": {
                    "bool": {
                        "filter": filters,
                        "must": [
                            {
                                "multi_match": {
                                    "query": text,
                                    "fields": ["title^2", "description"],
                                    "fuzziness": "AUTO",
                                }
                            }
                        ],
                    }
                },
                "size": size,
                "_source": {"excludes": ["embedding"]},
            },
        )
        return self._ads(result)

    def search_semantic(
        self,
        vector: list[float],
        size: int,
        min_score: float,
        category: Category | None = None,
        city: str | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
    ) -> list[Ad]:
        filters = self._filters(category, city, min_price, max_price)
        result = self._client.search(
            index=self._index,
            body={
                "query": {
                    "knn": {
                        "embedding": {
                            "vector": vector,
                            "min_score": min_score,
                            "filter": {"bool": {"filter": filters}},
                        }
                    }
                },
                "size": size,
                "_source": {"excludes": ["embedding"]},
            },
        )
        return self._ads(result)

    def list_filtered(
        self,
        size: int,
        category: Category | None = None,
        city: str | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
    ) -> list[Ad]:
        result = self._client.search(
            index=self._index,
            body={
                "query": {"bool": {"filter": self._filters(category, city, min_price, max_price)}},
                "sort": [{"created_at": "desc"}, {"id": "desc"}],
                "size": size,
                "_source": {"excludes": ["embedding"]},
            },
        )
        return self._ads(result)

    def active_cities(self) -> list[str]:
        result = self._client.search(
            index=self._index,
            body={
                "size": 0,
                "query": {"term": {"status": "ACTIVE"}},
                "aggs": {"cities": {"terms": {"field": "city", "size": 200}}},
            },
        )
        return [b["key"] for b in result["aggregations"]["cities"]["buckets"]]

    def count(self) -> int:
        return self._client.count(index=self._index)["count"]

    @staticmethod
    def _filters(
        category: Category | None = None,
        city: str | None = None,
        min_price: Decimal | None = None,
        max_price: Decimal | None = None,
    ) -> list[dict]:
        filters: list[dict] = [{"term": {"status": "ACTIVE"}}]
        if category is not None:
            filters.append({"term": {"category": category.value}})
        if city:
            filters.append({"term": {"city": city}})
        price_range = {}
        if min_price is not None:
            price_range["gte"] = float(min_price)
        if max_price is not None:
            price_range["lte"] = float(max_price)
        if price_range:
            filters.append({"range": {"price": price_range}})
        return filters

    def _ads(self, result: dict) -> list[Ad]:
        return [
            self._to_ad(hit["_source"], hit.get("_seq_no"), hit.get("_primary_term"))
            for hit in result["hits"]["hits"]
        ]

    @staticmethod
    def _to_ad(source: dict, seq_no: int | None, primary_term: int | None) -> Ad:
        data = {k: v for k, v in source.items() if k != "embedding"}
        data["price"] = Decimal(str(data["price"]))
        return Ad(**data, seq_no=seq_no, primary_term=primary_term)
