"""Input validation helpers for products, customers, and transactions.

Implement each validator so it returns the normalized value on success
and raises ShopValidationError on invalid input.
"""

from __future__ import annotations

import math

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

    stripped = validate_non_empty_text(value, field_name)
    if '/' in stripped:
        raise ShopValidationError(f"{field_name} must not contain '/'")

    return stripped


def validate_positive_price(value: float, field_name: str = "price") -> float:
    """Validate that a monetary price is finite and strictly greater than zero."""
    # TODO: Reject NaN/Inf/bool and values <= 0, raising ShopValidationError.

    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ShopValidationError(f"{field_name} must be a finite number")

    if value <= 0:
        raise ShopValidationError(f"{field_name} must be greater than zero")

    return float(value)

def validate_non_negative_quantity(value: int, field_name: str = "quantity") -> int:
    """Validate that stock quantity is an integer >= 0."""
    # TODO: Reject bool and values < 0, raising ShopValidationError.
    
    if not isinstance(value, int):
        raise ShopValidationError(f"{field_name} must be an integer")

    if value < 0:
        raise ShopValidationError(f"{field_name} must be non-negative")

    return value


def validate_positive_quantity(value: int, field_name: str = "quantity") -> int:
    """Validate that sold quantity is an integer > 0."""
    # TODO: Reject bool and values <= 0, raising ShopValidationError.
    
    if not isinstance(value, int):
        raise ShopValidationError(f"{field_name} must be an integer")

    # You can't sell 0 pieces.
    if value <= 0:
        raise ShopValidationError(f"{field_name} must be greater than zero")

    return value


def validate_stock_filter_range(
    quantity: int | None,
    min_quantity: int | None,
    max_quantity: int | None,
) -> tuple[int | None, int | None, int | None]:
    """Validate optional inventory filter parameters."""
    # TODO: Validate non-negative values and ensure min_quantity <= max_quantity.
    
    if quantity is not None:
        quantity = validate_non_negative_quantity(quantity, "quantity")

    if min_quantity is not None:
        min_quantity = validate_non_negative_quantity(min_quantity, "min_quantity")

    if max_quantity is not None:
        max_quantity = validate_non_negative_quantity(max_quantity, "max_quantity")

    if min_quantity is not None and max_quantity is not None:
        if min_quantity > max_quantity:
            raise ShopValidationError("min_quantity must not be greater than max_quantity")

    return (quantity, min_quantity, max_quantity)


def validate_email(value: str) -> str:
    """Validate and normalize a customer email address."""
    # TODO: Strip whitespace and validate email format; raise ShopValidationError if invalid.
    if not isinstance(value, str):
        raise ShopValidationError("Email must be a string")

    if "@" not in value or "." not in value:
        raise ShopValidationError("Email must contain '@' and '.'")

    return value.strip().lower()

def validate_phone_number(value: str) -> str:
    """Validate a customer phone number."""
    # TODO: Strip whitespace and check allowed phone characters / digit count.
    if not isinstance(value, str):
        raise ShopValidationError("Phone number must be a string")

    if not value.strip():
        raise ShopValidationError("Phone number must not be empty")

    value = value.strip()
    valid_chars = set("0123456789-+() ")     #+36 30 123 4567

    if not all(char in valid_chars for char in value):
        raise ShopValidationError("Phone number contains invalid characters")

    count_digits = len([i for i in value if i.isdigit()])
    if count_digits < 7 or count_digits > 20:
        raise ShopValidationError("Phone number must have between 7 and 20 digits")

    return value

def validate_transaction_items(
    items: list[TransactionItemCreateDTO],
) -> list[TransactionItemCreateDTO]:
    """Validate line items in a new sale transaction."""
    # TODO: Ensure items is non-empty and validate itemId, quantity (> 0), salePrice (> 0).

    if not items:
        raise ShopValidationError("Transaction must be non-empty")

    res = []
    for item in items:
        res.append(
            TransactionItemCreateDTO(
                itemId=validate_identifier(item.itemId, "itemId"),
                quantity=validate_positive_quantity(item.quantity, "quantity"),
                salePrice=validate_positive_price(item.salePrice, "salePrice"),
            )
        )

    return res