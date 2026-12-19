"""Unit tests for ItemService business logic."""

from __future__ import annotations

import pytest

from models.dto import ItemCreateDTO, ItemUpdateDTO
from services.exceptions import ConflictError, ResourceNotFoundError, ShopValidationError
from services.item_service import ItemService


def test_create_item_success(item_service: ItemService) -> None:
    """Creating an item with auto id and custom id should work."""
    payload1 = ItemCreateDTO(name="  Laptop  ", price=1000.0, quantity=5)
    created1 = item_service.create_item(payload1)

    assert created1.id != ""
    assert created1.name == "Laptop"
    assert created1.price == 1000.0
    assert created1.quantity == 5

    payload2 = ItemCreateDTO(id="sku-1", name="Mouse", price=20.0, quantity=10)
    created2 = item_service.create_item(payload2)

    assert created2.id == "sku-1"
    assert created2.name == "Mouse"


def test_create_item_failure(item_service: ItemService) -> None:
    """Duplicate id or invalid fields should raise errors."""
    payload = ItemCreateDTO(id="sku-1", name="Mouse", price=20.0, quantity=5)
    item_service.create_item(payload)

    with pytest.raises(ConflictError):
        item_service.create_item(payload)

    bad_price = ItemCreateDTO(name="Pen", price=-1.0, quantity=5)
    with pytest.raises(ShopValidationError):
        item_service.create_item(bad_price)

    bad_qty = ItemCreateDTO(name="Pen", price=2.0, quantity=-3)
    with pytest.raises(ShopValidationError):
        item_service.create_item(bad_qty)


def test_get_item_success(item_service: ItemService) -> None:
    """Fetching an existing item by id should return it."""
    payload = ItemCreateDTO(id="sku-1", name="Keyboard", price=50.0, quantity=4)
    item_service.create_item(payload)

    fetched = item_service.get_item("sku-1")

    assert fetched.id == "sku-1"
    assert fetched.name == "Keyboard"
    assert fetched.quantity == 4


def test_get_item_failure(item_service: ItemService) -> None:
    """Fetching a non-existent item should raise ResourceNotFoundError."""
    with pytest.raises(ResourceNotFoundError):
        item_service.get_item("not-exist")


def test_list_items_success(item_service: ItemService) -> None:
    """Listing items with and without stock filters should work."""
    item_service.create_item(ItemCreateDTO(id="i1", name="Zero", price=10.0, quantity=0))
    item_service.create_item(ItemCreateDTO(id="i2", name="Mid", price=10.0, quantity=5))
    item_service.create_item(ItemCreateDTO(id="i3", name="High", price=10.0, quantity=20))

    all_items = item_service.list_items()
    assert len(all_items) == 3

    zero_items = item_service.list_items(quantity=0)
    assert len(zero_items) == 1
    assert zero_items[0].id == "i1"

    range_items = item_service.list_items(min_quantity=1, max_quantity=10)
    assert len(range_items) == 1
    assert range_items[0].id == "i2"


def test_list_items_failure(item_service: ItemService) -> None:
    """Invalid stock filter range should fail."""
    with pytest.raises(ShopValidationError):
        item_service.list_items(min_quantity=10, max_quantity=2)


def test_update_item_success(item_service: ItemService) -> None:
    """Updating an existing item should save the new values."""
    item_service.create_item(ItemCreateDTO(id="sku-1", name="Mouse", price=20.0, quantity=5))

    payload = ItemUpdateDTO(id="sku-1", name="Mouse Pro", price=35.0, quantity=8)
    updated = item_service.update_item("sku-1", payload)

    assert updated.id == "sku-1"
    assert updated.name == "Mouse Pro"
    assert updated.price == 35.0
    assert updated.quantity == 8


def test_update_item_failure(item_service: ItemService) -> None:
    """Updating missing item or mismatched id should fail."""
    payload = ItemUpdateDTO(name="Mouse", price=20.0, quantity=5)
    with pytest.raises(ResourceNotFoundError):
        item_service.update_item("missing", payload)

    item_service.create_item(ItemCreateDTO(id="sku-1", name="Mouse", price=20.0, quantity=5))
    bad_payload = ItemUpdateDTO(id="sku-2", name="Mouse", price=20.0, quantity=5)
    with pytest.raises(ShopValidationError):
        item_service.update_item("sku-1", bad_payload)


def test_delete_item_success(item_service: ItemService) -> None:
    """Deleting an existing item should remove it."""
    item_service.create_item(ItemCreateDTO(id="sku-1", name="Cable", price=5.0, quantity=3))

    item_service.delete_item("sku-1")

    with pytest.raises(ResourceNotFoundError):
        item_service.get_item("sku-1")


def test_delete_item_failure(item_service: ItemService) -> None:
    """Deleting a non-existent item should raise ResourceNotFoundError."""
    with pytest.raises(ResourceNotFoundError):
        item_service.delete_item("missing")
