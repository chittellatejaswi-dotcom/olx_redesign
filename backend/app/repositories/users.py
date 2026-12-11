from opensearchpy import NotFoundError as OSNotFoundError
from opensearchpy import OpenSearch
from opensearchpy.exceptions import ConflictError as OSConflictError

from app.core.config import Settings
from app.core.exceptions import ConflictError
from app.domain import User


class UserRepository:
    """Users are keyed by username, so the document id enforces uniqueness."""

    def __init__(self, client: OpenSearch, settings: Settings) -> None:
        self._client = client
        self._index = settings.index_name("users")

    def get(self, username: str) -> User | None:
        try:
            hit = self._client.get(index=self._index, id=username)
        except OSNotFoundError:
            return None
        return User(**hit["_source"])

    def create(self, user: User) -> None:
        try:
            self._client.index(
                index=self._index,
                id=user.username,
                body=user.model_dump(mode="json"),
                op_type="create",
                refresh="wait_for",
            )
        except OSConflictError as exc:
            raise ConflictError("Username is already taken.") from exc
