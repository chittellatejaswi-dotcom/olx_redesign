import uuid

from app.core.config import Settings
from app.core.exceptions import ForbiddenError, MarketplaceError, NotFoundError
from app.domain import Ad, Category
from app.repositories.ad_images import AdImageRepository, StoredImage
from app.repositories.ads import AdRepository
from app.schemas.ad import AdCreate
from app.services.auth import AuthService
from app.services.embedding import Embedder


def detect_image_type(data: bytes) -> str | None:
    """Identify the image from its magic bytes; the client-supplied content type is never trusted."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


class AdService:
    def __init__(
        self,
        ads: AdRepository,
        images: AdImageRepository,
        auth: AuthService,
        embedder: Embedder,
        settings: Settings,
    ) -> None:
        self._ads = ads
        self._images = images
        self._auth = auth
        self._embedder = embedder
        self._settings = settings

    def list_active(self, category: Category | None, page: int, size: int) -> tuple[list[Ad], int]:
        return self._ads.list_active(category, page, size)

    def get_ad(self, ad_id: str) -> Ad:
        ad = self._ads.get(ad_id)
        if ad is None:
            raise NotFoundError("Ad not found")
        return ad

    def ads_by_seller(self, username: str) -> list[Ad]:
        return self._ads.list_by_seller(username)

    def get_image(self, ad_id: str) -> StoredImage:
        image = self._images.get(ad_id)
        if image is None:
            raise NotFoundError("Image not found")
        return image

    def create_ad(self, data: AdCreate, image: bytes | None, username: str) -> Ad:
        seller = self._auth.require_user(username)
        content_type = self._validate_image(image) if image else None

        ad = Ad(
            id=uuid.uuid4().hex,
            title=data.title,
            description=data.description,
            category=data.category,
            price=data.price,
            city=data.city,
            seller_username=seller.username,
            seller_name=seller.full_name,
            image_uploaded=content_type is not None,
        )
        if image and content_type:
            self._images.save(ad.id, content_type, image)
        self._ads.save(ad, self._embedder.embed(ad.embedding_text()))
        return ad

    def delete_ad(self, ad_id: str, username: str) -> None:
        ad = self.get_ad(ad_id)
        if ad.seller_username != username:
            raise ForbiddenError("You can only delete your own ads.")
        if not ad.is_active:
            raise MarketplaceError("Sold ads cannot be deleted.")
        self._ads.delete(ad_id)
        self._images.delete(ad_id)

    def _validate_image(self, image: bytes) -> str:
        if len(image) > self._settings.max_image_bytes:
            raise MarketplaceError("Image must be 2 MB or smaller.")
        content_type = detect_image_type(image)
        if content_type is None:
            raise MarketplaceError("Only JPEG, PNG, GIF or WEBP images are allowed.")
        return content_type
