"""Unit tests for TransactionService business logic."""

from __future__ import annotations

import pytest

from models.dto import (
    CustomerCreateDTO,
    ItemCreateDTO,
    TransactionCreateDTO,
    TransactionItemCreateDTO,
)
from services.customer_service import CustomerService
from services.exceptions import ConflictError, ResourceNotFoundError, ShopValidationError
from services.item_service import ItemService
from services.transaction_service import TransactionService


def test_create_transaction_success(
    item_service: ItemService,
    customer_service: CustomerService,
    transaction_service: TransactionService,
) -> None:
    """Recording a sale should deduct stock and calculate totalAmount."""
    item_service.create_item(ItemCreateDTO(id="p1", name="Pen", price=1.0, quantity=10))
    customer = customer_service.create_customer(
        CustomerCreateDTO(
            name="Alice",
            email="alice@test.com",
            phoneNumber="+36 30 123 4567",
        )
    )

    # Also test duplicate itemId in one transaction and Decimal precision.
    payload = TransactionCreateDTO(
        customerId=customer.id,
        items=[
            TransactionItemCreateDTO(itemId="p1", quantity=1, salePrice=0.1),
            TransactionItemCreateDTO(itemId="p1", quantity=2, salePrice=0.1),
        ],
    )
    tx = transaction_service.create_transaction(payload)

    assert tx.id != ""
    assert tx.customerId == customer.id
    assert tx.canceled is False
    assert tx.totalAmount == 0.3
    assert len(tx.items) == 2

    updated_item = item_service.get_item("p1")
    assert updated_item.quantity == 7


def test_create_transaction_without_customer_success(
    item_service: ItemService,
    transaction_service: TransactionService,
) -> None:
    """Recording a sale without customerId should work."""
    item_service.create_item(ItemCreateDTO(id="p1", name="Book", price=10.0, quantity=5))

    payload = TransactionCreateDTO(
        items=[TransactionItemCreateDTO(itemId="p1", quantity=2, salePrice=10.5)]
    )
    tx = transaction_service.create_transaction(payload)

    assert tx.customerId is None
    assert tx.totalAmount == 21.0
    assert item_service.get_item("p1").quantity == 3


def test_create_transaction_failure_insufficient_stock(
    item_service: ItemService,
    transaction_service: TransactionService,
) -> None:
    """Selling more than available stock should fail without changing stock."""
    item_service.create_item(ItemCreateDTO(id="p1", name="Book", price=10.0, quantity=2))

    payload = TransactionCreateDTO(
        items=[TransactionItemCreateDTO(itemId="p1", quantity=5, salePrice=10.0)]
    )
    with pytest.raises(ShopValidationError):
        transaction_service.create_transaction(payload)

    assert item_service.get_item("p1").quantity == 2


def test_create_transaction_failure_invalid_or_missing(
    item_service: ItemService,
    transaction_service: TransactionService,
) -> None:
    """Empty items, unknown item, or unknown customer should fail."""
    item_service.create_item(ItemCreateDTO(id="p1", name="Book", price=10.0, quantity=5))

    with pytest.raises(ShopValidationError):
        transaction_service.create_transaction(TransactionCreateDTO(items=[]))

    bad_item = TransactionCreateDTO(
        items=[TransactionItemCreateDTO(itemId="missing", quantity=1, salePrice=10.0)]
    )
    with pytest.raises(ResourceNotFoundError):
        transaction_service.create_transaction(bad_item)

    bad_customer = TransactionCreateDTO(
        customerId="missing-customer",
        items=[TransactionItemCreateDTO(itemId="p1", quantity=1, salePrice=10.0)],
    )
    with pytest.raises(ResourceNotFoundError):
        transaction_service.create_transaction(bad_customer)


def test_get_and_list_transactions(
    item_service: ItemService,
    transaction_service: TransactionService,
) -> None:
    """Getting by id and listing with canceled filter should work."""
    item_service.create_item(ItemCreateDTO(id="p1", name="Pen", price=2.0, quantity=10))

    tx1 = transaction_service.create_transaction(
        TransactionCreateDTO(
            items=[TransactionItemCreateDTO(itemId="p1", quantity=2, salePrice=2.0)]
        )
    )
    tx2 = transaction_service.create_transaction(
        TransactionCreateDTO(
            items=[TransactionItemCreateDTO(itemId="p1", quantity=1, salePrice=2.0)]
        )
    )
    transaction_service.cancel_transaction(tx2.id)

    fetched = transaction_service.get_transaction(tx1.id)
    assert fetched.id == tx1.id

    all_tx = transaction_service.list_transactions()
    assert len(all_tx) == 2

    active_tx = transaction_service.list_transactions(canceled=False)
    assert len(active_tx) == 1
    assert active_tx[0].id == tx1.id

    canceled_tx = transaction_service.list_transactions(canceled=True)
    assert len(canceled_tx) == 1
    assert canceled_tx[0].id == tx2.id

    with pytest.raises(ResourceNotFoundError):
        transaction_service.get_transaction("missing-tx")


def test_cancel_transaction_success(
    item_service: ItemService,
    transaction_service: TransactionService,
) -> None:
    """Canceling a transaction should mark it canceled and restore stock."""
    item_service.create_item(ItemCreateDTO(id="p1", name="Laptop", price=1000.0, quantity=5))

    tx = transaction_service.create_transaction(
        TransactionCreateDTO(
            items=[TransactionItemCreateDTO(itemId="p1", quantity=2, salePrice=950.0)]
        )
    )
    assert item_service.get_item("p1").quantity == 3

    canceled = transaction_service.cancel_transaction(tx.id)

    assert canceled.canceled is True
    assert item_service.get_item("p1").quantity == 5


def test_cancel_transaction_conflict(
    item_service: ItemService,
    transaction_service: TransactionService,
) -> None:
    """Canceling an already-canceled transaction should raise ConflictError."""
    item_service.create_item(ItemCreateDTO(id="p1", name="Laptop", price=1000.0, quantity=5))

    tx = transaction_service.create_transaction(
        TransactionCreateDTO(
            items=[TransactionItemCreateDTO(itemId="p1", quantity=2, salePrice=950.0)]
        )
    )
    transaction_service.cancel_transaction(tx.id)

    with pytest.raises(ConflictError):
        transaction_service.cancel_transaction(tx.id)

    # Stock should not be restored twice.
    assert item_service.get_item("p1").quantity == 5


def test_cancel_transaction_not_found(transaction_service: TransactionService) -> None:
    """Canceling a non-existent transaction should raise ResourceNotFoundError."""
    with pytest.raises(ResourceNotFoundError):
        transaction_service.cancel_transaction("missing-tx")
