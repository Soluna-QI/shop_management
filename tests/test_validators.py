"""Unit tests for validator helpers (at least 1 success + 1 failure test per validator)."""

from __future__ import annotations

import math

import pytest

from models.dto import TransactionItemCreateDTO
from services.exceptions import ShopValidationError
from services.validators import (
    validate_email,
    validate_identifier,
    validate_non_empty_text,
    validate_non_negative_quantity,
    validate_phone_number,
    validate_positive_price,
    validate_positive_quantity,
    validate_stock_filter_range,
    validate_transaction_items,
)


def test_validate_non_empty_text_success() -> None:
    """Valid text should be stripped and returned."""
    assert validate_non_empty_text("  Laptop  ", "name") == "Laptop"


def test_validate_non_empty_text_failure() -> None:
    """Whitespace-only text should raise ShopValidationError."""
    with pytest.raises(ShopValidationError):
        validate_non_empty_text("   ", "name")


def test_validate_identifier_success() -> None:
    """Valid id should be stripped."""
    res = validate_identifier("  item-1  ", "id")
    assert res == "item-1"


def test_validate_identifier_failure() -> None:
    """Empty id or id with '/' should fail."""
    with pytest.raises(ShopValidationError):
        validate_identifier("   ", "id")

    with pytest.raises(ShopValidationError):
        validate_identifier("item/1", "id")


def test_validate_positive_price_success() -> None:
    """Positive numbers should return float."""
    assert validate_positive_price(15, "price") == 15.0
    assert validate_positive_price(9.99, "price") == 9.99


def test_validate_positive_price_failure() -> None:
    """Zero, negative, nan, and inf prices should fail."""
    with pytest.raises(ShopValidationError):
        validate_positive_price(0, "price")

    with pytest.raises(ShopValidationError):
        validate_positive_price(-10.5, "price")

    with pytest.raises(ShopValidationError):
        validate_positive_price(math.nan, "price")

    with pytest.raises(ShopValidationError):
        validate_positive_price(math.inf, "price")


def test_validate_non_negative_quantity_success() -> None:
    """Zero and positive quantities should pass."""
    assert validate_non_negative_quantity(0, "quantity") == 0
    assert validate_non_negative_quantity(10, "quantity") == 10


def test_validate_non_negative_quantity_failure() -> None:
    """Negative quantity should fail."""
    with pytest.raises(ShopValidationError):
        validate_non_negative_quantity(-1, "quantity")


def test_validate_positive_quantity_success() -> None:
    """Quantity greater than 0 should pass."""
    assert validate_positive_quantity(5, "quantity") == 5


def test_validate_positive_quantity_failure() -> None:
    """Zero or negative sold quantity should fail."""
    # You can't sell 0 pieces.
    with pytest.raises(ShopValidationError):
        validate_positive_quantity(0, "quantity")

    with pytest.raises(ShopValidationError):
        validate_positive_quantity(-3, "quantity")


def test_validate_stock_filter_range_success() -> None:
    """Valid filter bounds should return the tuple."""
    res = validate_stock_filter_range(None, 0, 10)
    assert res == (None, 0, 10)

    res2 = validate_stock_filter_range(5, None, None)
    assert res2 == (5, None, None)


def test_validate_stock_filter_range_failure() -> None:
    """Negative filter or min > max should fail."""
    with pytest.raises(ShopValidationError):
        validate_stock_filter_range(-1, None, None)

    with pytest.raises(ShopValidationError):
        validate_stock_filter_range(None, 10, 5)


def test_validate_email_success() -> None:
    """Email should be stripped and lowercased."""
    res = validate_email("  Alice@Test.COM  ")
    assert res == "alice@test.com"


def test_validate_email_failure() -> None:
    """Email without '@' or '.' should fail."""
    with pytest.raises(ShopValidationError):
        validate_email("alice.test.com")

    with pytest.raises(ShopValidationError):
        validate_email("alice@test")


def test_validate_phone_number_success() -> None:
    """Valid phone format should pass and be stripped."""
    res = validate_phone_number("  +36 30 123 4567  ")
    assert res == "+36 30 123 4567"


def test_validate_phone_number_failure() -> None:
    """Empty phone, bad characters, or wrong digit count should fail."""
    with pytest.raises(ShopValidationError):
        validate_phone_number("   ")

    with pytest.raises(ShopValidationError):
        validate_phone_number("+36 30 abc 4567")

    with pytest.raises(ShopValidationError):
        validate_phone_number("123456")

    with pytest.raises(ShopValidationError):
        validate_phone_number("123456789012345678901")


def test_validate_transaction_items_success() -> None:
    """Valid transaction items list should be returned."""
    items = [
        TransactionItemCreateDTO(itemId="  item-1  ", quantity=2, salePrice=10.5),
    ]

    res = validate_transaction_items(items)

    assert len(res) == 1
    assert res[0].itemId == "item-1"
    assert res[0].quantity == 2
    assert res[0].salePrice == 10.5


def test_validate_transaction_items_failure() -> None:
    """Empty list or invalid item fields should fail."""
    with pytest.raises(ShopValidationError):
        validate_transaction_items([])

    bad_qty = [TransactionItemCreateDTO(itemId="item-1", quantity=0, salePrice=10.0)]
    with pytest.raises(ShopValidationError):
        validate_transaction_items(bad_qty)

    bad_price = [TransactionItemCreateDTO(itemId="item-1", quantity=1, salePrice=-5.0)]
    with pytest.raises(ShopValidationError):
        validate_transaction_items(bad_price)
