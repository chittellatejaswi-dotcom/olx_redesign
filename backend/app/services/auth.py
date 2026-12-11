from app.core.config import Settings
from app.core.exceptions import AuthenticationError, NotFoundError
from app.core.security import create_access_token, hash_password, verify_password
from app.domain import User
from app.repositories.users import UserRepository
from app.schemas.auth import TokenResponse, UserResponse


class AuthService:
    def __init__(self, users: UserRepository, settings: Settings) -> None:
        self._users = users
        self._settings = settings
        # Checked when the user does not exist, so response time does not reveal valid usernames.
        self._dummy_hash = hash_password("not-a-real-password")

    def login(self, username: str, password: str) -> TokenResponse:
        user = self._users.get(username)
        valid = verify_password(password, user.password_hash if user else self._dummy_hash)
        if user is None or not valid:
            raise AuthenticationError("Invalid username or password.")
        return TokenResponse(
            access_token=create_access_token(user.username, self._settings),
            user=UserResponse.from_user(user),
        )

    def require_user(self, username: str) -> User:
        user = self._users.get(username)
        if user is None:
            raise NotFoundError("User not found")
        return user
