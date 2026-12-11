import logging

from opensearchpy import OpenSearch

from app.core.config import Settings

logger = logging.getLogger(__name__)


def create_client(settings: Settings) -> OpenSearch:
    return OpenSearch(hosts=[settings.opensearch_url], timeout=30, max_retries=2, retry_on_timeout=True)


def _users_mapping() -> dict:
    return {
        "dynamic": "strict",
        "properties": {
            "username": {"type": "keyword"},
            "password_hash": {"type": "keyword", "index": False},
            "full_name": {"type": "text"},
            "email": {"type": "keyword"},
            "phone": {"type": "keyword", "index": False},
            "city": {"type": "keyword"},
            "created_at": {"type": "date"},
        },
    }


def _ads_mapping(embedding_dim: int) -> dict:
    return {
        "dynamic": "strict",
        "properties": {
            "id": {"type": "keyword"},
            "title": {"type": "text"},
            "description": {"type": "text"},
            "category": {"type": "keyword"},
            "price": {"type": "scaled_float", "scaling_factor": 100},
            "city": {"type": "keyword"},
            "status": {"type": "keyword"},
            "seller_username": {"type": "keyword"},
            "seller_name": {"type": "keyword", "index": False},
            "buyer_username": {"type": "keyword"},
            "image_uploaded": {"type": "boolean"},
            "created_at": {"type": "date"},
            "sold_at": {"type": "date"},
            "embedding": {
                "type": "knn_vector",
                "dimension": embedding_dim,
                "method": {
                    "name": "hnsw",
                    "space_type": "cosinesimil",
                    "engine": "lucene",
                },
            },
        },
    }


def _ad_images_mapping() -> dict:
    return {
        "dynamic": "strict",
        "properties": {
            "content_type": {"type": "keyword", "index": False},
            "data": {"type": "binary"},
        },
    }


def _payments_mapping() -> dict:
    return {
        "dynamic": "strict",
        "properties": {
            "transaction_id": {"type": "keyword"},
            "ad_id": {"type": "keyword"},
            "ad_title": {"type": "text"},
            "buyer_username": {"type": "keyword"},
            "seller_username": {"type": "keyword"},
            "amount": {"type": "scaled_float", "scaling_factor": 100},
            "method": {"type": "keyword"},
            "masked_instrument": {"type": "keyword", "index": False},
            "status": {"type": "keyword"},
            "failure_reason": {"type": "keyword", "index": False},
            "created_at": {"type": "date"},
        },
    }


def ensure_indices(client: OpenSearch, settings: Settings) -> None:
    """Create the indices on first start; existing indices are left untouched."""
    definitions = {
        "users": ({}, _users_mapping()),
        "ads": ({"knn": True}, _ads_mapping(settings.embedding_dim)),
        "ad-images": ({}, _ad_images_mapping()),
        "payments": ({}, _payments_mapping()),
    }
    for name, (index_settings, mappings) in definitions.items():
        index = settings.index_name(name)
        if client.indices.exists(index=index):
            continue
        body = {
            "settings": {"index": {"number_of_shards": 1, "number_of_replicas": 0, **index_settings}},
            "mappings": mappings,
        }
        client.indices.create(index=index, body=body)
        logger.info("Created OpenSearch index %s", index)

    indices = ",".join(settings.index_name(name) for name in definitions)
    health = client.cluster.health(
        index=indices,
        params={"wait_for_status": "yellow", "timeout": "60s"},
        request_timeout=65,
    )
    if health["timed_out"]:
        raise RuntimeError(
            "OpenSearch primary shards are not ready after 60 seconds. "
            "Check http://localhost:9200/_cluster/health and Docker logs before restarting the backend."
        )
