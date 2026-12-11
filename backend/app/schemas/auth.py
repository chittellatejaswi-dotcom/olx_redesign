from pydantic import BaseModel, Field

from app.domain import User


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    username: str
    full_name: str
    city: str | None = None

    @classmethod
    def from_user(cls, user: User) -> "UserResponse":
        return cls(username=user.username, full_name=user.full_name, city=user.city)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105
    user: UserResponse
