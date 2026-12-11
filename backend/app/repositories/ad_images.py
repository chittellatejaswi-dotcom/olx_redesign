import base64
from dataclasses import dataclass

from opensearchpy import NotFoundError as OSNotFoundError
from opensearchpy import OpenSearch

from app.core.config import Settings


@dataclass(frozen=True)
class StoredImage:
    content_type: str
    data: bytes


class AdImageRepository:
    def __init__(self, client: OpenSearch, settings: Settings) -> None:
        self._client = client
        self._index = settings.index_name("ad-images")

    def save(self, ad_id: str, content_type: str, data: bytes) -> None:
        body = {"content_type": content_type, "data": base64.b64encode(data).decode("ascii")}
        self._client.index(index=self._index, id=ad_id, body=body, refresh="wait_for")

    def get(self, ad_id: str) -> StoredImage | None:
        try:
            hit = self._client.get(index=self._index, id=ad_id)
        except OSNotFoundError:
            return None
        source = hit["_source"]
        return StoredImage(source["content_type"], base64.b64decode(source["data"]))

    def delete(self, ad_id: str) -> None:
        self._client.delete(index=self._index, id=ad_id, refresh="wait_for", ignore=[404])
