"""Input validation helpers for products, customers, and transactions.

Implement each validator so it returns the normalized value on success
and raises ShopValidationError on invalid input.
"""

from __future__ import annotations

from models.dto import TransactionItemCreateDTO
from services.exceptions import ShopValidationError


def validate_non_empty_text(value: str, field_name: str) -> str:
    """Validate that a string is not empty or whitespace-only and return stripped text."""
    # Example starter validator (already implemented as a reference):
    stripped = value.strip()
    if not stripped:
        raise ShopValidationError(f"{field_name} must not be empty")
    return stripped


def validate_identifier(value: str, field_name: str = "id") -> str:
    """Validate a custom or path identifier (non-empty, stripped, no '/')."""
    # TODO: Check non-empty text and disallow '/' so URL routing cannot break.
    raise NotImplementedError("TODO: implement validate_identifier")


def validate_positive_price(value: float, field_name: str = "price") -> float:
    """Validate that a monetary price is finite and strictly greater than zero."""
    # TODO: Reject NaN/Inf/bool and values <= 0, raising ShopValidationError.
    raise NotImplementedError("TODO: implement validate_positive_price")


def validate_non_negative_quantity(value: int, field_name: str = "quantity") -> int:
    """Validate that stock quantity is an integer >= 0."""
    # TODO: Reject bool and values < 0, raising ShopValidationError.
    raise NotImplementedError("TODO: implement validate_non_negative_quantity")


def validate_positive_quantity(value: int, field_name: str = "quantity") -> int:
    """Validate that sold quantity is an integer > 0."""
    # TODO: Reject bool and values <= 0, raising ShopValidationError.
    raise NotImplementedError("TODO: implement validate_positive_quantity")


def validate_stock_filter_range(
    quantity: int | None,
    min_quantity: int | None,
    max_quantity: int | None,
) -> tuple[int | None, int | None, int | None]:
    """Validate optional inventory filter parameters."""
    # TODO: Validate non-negative values and ensure min_quantity <= max_quantity.
    raise NotImplementedError("TODO: implement validate_stock_filter_range")


def validate_email(value: str) -> str:
    """Validate and normalize a customer email address."""
    # TODO: Strip whitespace and validate email format; raise ShopValidationError if invalid.
    raise NotImplementedError("TODO: implement validate_email")


def validate_phone_number(value: str) -> str:
    """Validate a customer phone number."""
    # TODO: Strip whitespace and check allowed phone characters / digit count.
    raise NotImplementedError("TODO: implement validate_phone_number")


def validate_transaction_items(
    items: list[TransactionItemCreateDTO],
) -> list[TransactionItemCreateDTO]:
    """Validate line items in a new sale transaction."""
    # TODO: Ensure items is non-empty and validate itemId, quantity (> 0), salePrice (> 0).
    raise NotImplementedError("TODO: implement validate_transaction_items")
