"""Unit tests for validator helpers (at least 1 success + 1 failure test per validator)."""

from __future__ import annotations

import pytest

from services.exceptions import ShopValidationError
from services.validators import validate_non_empty_text


def test_validate_non_empty_text_success() -> None:
    """Valid text should be stripped and returned."""
    assert validate_non_empty_text("  Laptop  ", "name") == "Laptop"


def test_validate_non_empty_text_failure() -> None:
    """Whitespace-only text should raise ShopValidationError."""
    with pytest.raises(ShopValidationError):
        validate_non_empty_text("   ", "name")


# TODO: Add >= 1 success and 1 failure test for every other validator in validators.py:
# - validate_identifier
# - validate_positive_price
# - validate_non_negative_quantity
# - validate_positive_quantity
# - validate_stock_filter_range
# - validate_email
# - validate_phone_number
# - validate_transaction_items


@pytest.mark.skip(reason="TODO: implement after completing services/validators.py")
def test_validators_todo_placeholder() -> None:
    """Placeholder reminding you to write unit tests for every validator."""
