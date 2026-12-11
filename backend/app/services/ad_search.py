from dataclasses import dataclass
from decimal import Decimal

from app.core.config import Settings
from app.domain import Ad
from app.repositories.ads import AdRepository
from app.services.embedding import Embedder
from app.services.query_parser import ParsedQuery

_RRF_K = 60


@dataclass(frozen=True)
class SearchResult:
    ads: list[Ad]
    keywords_used: bool


class AdSearchService:
    """Hybrid retrieval: BM25 keyword search and k-NN semantic search fused with reciprocal rank fusion."""

    def __init__(self, ads: AdRepository, embedder: Embedder, settings: Settings) -> None:
        self._ads = ads
        self._embedder = embedder
        self._min_score = settings.semantic_min_score

    def latest(self, size: int) -> list[Ad]:
        return self._ads.list_filtered(size)

    def search(self, text: str, query: ParsedQuery, size: int) -> SearchResult:
        filters = {
            "category": query.category,
            "city": query.city,
            "min_price": query.min_price,
            "max_price": query.max_price,
        }
        if not query.keywords:
            return SearchResult(self._ads.list_filtered(size, **filters), keywords_used=False)

        lexical = self._ads.search_lexical(" ".join(query.keywords), size, **filters)
        semantic = self._ads.search_semantic(
            self._embedder.embed(text), size, self._min_score, **filters
        )
        fused = _reciprocal_rank_fusion(lexical, semantic)[:size]
        if fused or not query.has_filters:
            return SearchResult(fused, keywords_used=True)
        # Nothing matched the keywords: fall back to the structured filters alone.
        return SearchResult(self._ads.list_filtered(size, **filters), keywords_used=False)


def _reciprocal_rank_fusion(*rankings: list[Ad]) -> list[Ad]:
    scores: dict[str, Decimal] = {}
    by_id: dict[str, Ad] = {}
    for ranking in rankings:
        for rank, ad in enumerate(ranking):
            by_id[ad.id] = ad
            scores[ad.id] = scores.get(ad.id, Decimal(0)) + Decimal(1) / (_RRF_K + rank + 1)
    return [by_id[ad_id] for ad_id in sorted(scores, key=scores.__getitem__, reverse=True)]
