from fastapi import APIRouter

from app.api.deps import ContainerDep, CurrentUser
from app.schemas.auth import LoginRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(body: LoginRequest, container: ContainerDep) -> TokenResponse:
    return container.auth.login(body.username, body.password)


@router.get("/me")
def me(username: CurrentUser, container: ContainerDep) -> UserResponse:
    return UserResponse.from_user(container.auth.require_user(username))
