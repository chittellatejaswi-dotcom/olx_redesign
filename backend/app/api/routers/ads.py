from typing import Annotated

from fastapi import APIRouter, File, Form, Query, Response, UploadFile, status

from app.api.deps import ContainerDep, CurrentUser
from app.domain import Category
from app.schemas.ad import AdCreate, AdPage, AdResponse, CategoryResponse

router = APIRouter(tags=["ads"])


@router.get("/categories")
def categories() -> list[CategoryResponse]:
    return [CategoryResponse(value=c, label=c.display_name) for c in Category]


@router.get("/ads")
def list_ads(
    container: ContainerDep,
    category: Category | None = None,
    page: Annotated[int, Query(ge=0)] = 0,
    size: Annotated[int, Query(ge=1, le=60)] = 24,
) -> AdPage:
    ads, total = container.ads.list_active(category, page, size)
    return AdPage(items=[AdResponse.from_ad(a) for a in ads], total=total, page=page, size=size)


@router.post("/ads", status_code=status.HTTP_201_CREATED)
def create_ad(
    form: Annotated[AdCreate, Form()],
    container: ContainerDep,
    username: CurrentUser,
    image: Annotated[UploadFile | None, File()] = None,
) -> AdResponse:
    limit = container.settings.max_image_bytes
    # Read one byte past the limit so oversized uploads are rejected without buffering them fully.
    data = image.file.read(limit + 1) if image and image.filename else None
    ad = container.ads.create_ad(form, data or None, username)
    return AdResponse.from_ad(ad)


@router.get("/ads/{ad_id}")
def get_ad(ad_id: str, container: ContainerDep) -> AdResponse:
    return AdResponse.from_ad(container.ads.get_ad(ad_id))


@router.get("/ads/{ad_id}/image")
def get_ad_image(ad_id: str, container: ContainerDep) -> Response:
    image = container.ads.get_image(ad_id)
    return Response(
        content=image.data,
        media_type=image.content_type,
        headers={"Cache-Control": "public, max-age=86400", "X-Content-Type-Options": "nosniff"},
    )


@router.delete("/ads/{ad_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ad(ad_id: str, container: ContainerDep, username: CurrentUser) -> None:
    container.ads.delete_ad(ad_id, username)


@router.get("/me/ads")
def my_ads(container: ContainerDep, username: CurrentUser) -> list[AdResponse]:
    return [AdResponse.from_ad(a) for a in container.ads.ads_by_seller(username)]
