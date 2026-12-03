"""Unit tests for ItemService business logic."""

from __future__ import annotations

import pytest

from services.item_service import ItemService

# TODO: Write at least 2 unit tests (1 success + 1 failure) for each state-changing method:
# - create_item (success: auto id / custom barcode id; failure: duplicate id / invalid price/qty)
# - update_item (success: update fields; failure: not found / invalid fields)
# - delete_item (success: delete existing; failure: not found)
# Also test get_item and list_items filtering by stock quantity.


@pytest.mark.skip(reason="TODO: implement after completing services/item_service.py")
def test_create_item_success(item_service: ItemService) -> None:
    """Verify creating an item succeeds."""
    _ = item_service


@pytest.mark.skip(reason="TODO: implement after completing services/item_service.py")
def test_create_item_failure(item_service: ItemService) -> None:
    """Verify creating an invalid or duplicate item fails."""
    _ = item_service
