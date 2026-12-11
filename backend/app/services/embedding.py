import hashlib
import math
import re
import threading
from typing import Protocol

from app.core.config import Settings

_TOKEN = re.compile(r"[a-z0-9]+")


class Embedder(Protocol):
    def embed(self, text: str) -> list[float]: ...


class HashEmbedder:
    """Deterministic bag-of-words/trigram embedding. Needs no model download; used for tests and offline runs."""

    def __init__(self, dim: int) -> None:
        self._dim = dim

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self._dim
        for token in _TOKEN.findall(text.lower()):
            for feature in self._features(token):
                digest = hashlib.blake2b(feature.encode(), digest_size=8).digest()
                bucket = int.from_bytes(digest[:4], "big") % self._dim
                vector[bucket] += 1.0 if digest[4] % 2 == 0 else -1.0
        norm = math.sqrt(sum(v * v for v in vector)) or 1.0
        return [v / norm for v in vector]

    @staticmethod
    def _features(token: str) -> list[str]:
        padded = f"#{token}#"
        trigrams = [padded[i : i + 3] for i in range(len(padded) - 2)]
        return [token, *trigrams]


class FastEmbedEmbedder:
    """Local ONNX sentence embedding model (downloaded on first use, then cached)."""

    def __init__(self, model_name: str, cache_dir: str) -> None:
        self._model_name = model_name
        self._cache_dir = cache_dir
        self._model = None
        self._lock = threading.Lock()

    def embed(self, text: str) -> list[float]:
        return [float(v) for v in next(iter(self._load().embed([text])))]

    def _load(self):
        with self._lock:
            if self._model is None:
                from fastembed import TextEmbedding

                self._model = TextEmbedding(model_name=self._model_name, cache_dir=self._cache_dir)
            return self._model


def build_embedder(settings: Settings) -> Embedder:
    if settings.embedding_provider == "hash":
        return HashEmbedder(settings.embedding_dim)
    return FastEmbedEmbedder(settings.embedding_model, settings.embedding_cache_dir)
