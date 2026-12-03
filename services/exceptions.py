"""Domain exceptions mapped to HTTP status codes in app.py."""


class ShopError(Exception):
    """Base domain exception for the Shop Management service."""


class ShopValidationError(ShopError):
    """Raised when input data or business rules are invalid (HTTP 400)."""


class ResourceNotFoundError(ShopError):
    """Raised when a requested resource does not exist (HTTP 404)."""


class ConflictError(ShopError):
    """Raised on uniqueness or state conflict (HTTP 409)."""
