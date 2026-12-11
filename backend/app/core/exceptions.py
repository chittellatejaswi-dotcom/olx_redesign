class MarketplaceError(Exception):
    """Business rule violation that is safe to show to the user."""

    status_code = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(MarketplaceError):
    status_code = 404


class ForbiddenError(MarketplaceError):
    status_code = 403


class ConflictError(MarketplaceError):
    status_code = 409


class AuthenticationError(MarketplaceError):
    status_code = 401
