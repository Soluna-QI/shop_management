"""Business logic service for sales transactions and cancellations."""

from __future__ import annotations

import uuid
from decimal import Decimal

from models.dao import (
    CustomerDAO,
    DataConflictError,
    DataNotFoundError,
    DataValidationError,
    ItemDAO,
    TransactionDAO,
)
from models.dto import TransactionCreateDTO, TransactionDTO, TransactionItemDTO
from services import validators
from services.exceptions import ConflictError, ResourceNotFoundError, ShopValidationError


class TransactionService:
    """Service handling checkout recording, querying, and refund cancellations."""

    def __init__(
        self,
        transaction_dao: TransactionDAO,
        item_dao: ItemDAO,
        customer_dao: CustomerDAO,
    ) -> None:
        self.transaction_dao = transaction_dao
        self.item_dao = item_dao
        self.customer_dao = customer_dao

    def create_transaction(self, payload: TransactionCreateDTO) -> TransactionDTO:
        """Record a new sale transaction, deduct inventory stock, and compute totalAmount."""
        validated_items = validators.validate_transaction_items(payload.items)
        if payload.customerId is not None:
            validated_id = validators.validate_identifier(payload.customerId, 'id')
        else:
            validated_id = None

        dict_quantities: dict[str, int] = {}
        amount = Decimal("0")
        new_items: list[TransactionItemDTO] = []
        for item in validated_items:
            dict_quantities[item.itemId] = dict_quantities.get(item.itemId, 0) + item.quantity
            amount += Decimal(str(item.salePrice)) * item.quantity
            new_items.append(
                TransactionItemDTO(
                    id=item.itemId,
                    quantity=item.quantity,
                    salePrice=item.salePrice,
                )
            )

        try:
            return self.transaction_dao.create_sale(
                transaction_id = str(uuid.uuid4()),
                items = new_items,
                total_amount = float(amount),
                customer_id = validated_id,
                stock_deductions = dict_quantities
            )
        except DataNotFoundError as exc:
            raise ResourceNotFoundError(str(exc)) from exc
        except DataValidationError as exc:
            raise ShopValidationError(str(exc)) from exc

    def get_transaction(self, transaction_id: str) -> TransactionDTO:
        """Retrieve a transaction by id or raise ResourceNotFoundError."""
        validated_id = validators.validate_identifier(transaction_id, 'id')
        transaction = self.transaction_dao.get_by_id(validated_id)

        if transaction is None:
            raise ResourceNotFoundError(f'Transaction {transaction_id} not found')
        return transaction

    def list_transactions(self, *, canceled: bool | None = None) -> list[TransactionDTO]:
        """List all transactions, optionally filtered by cancellation status."""
        return self.transaction_dao.list_all(canceled = canceled)

    def cancel_transaction(self, transaction_id: str) -> TransactionDTO:
        """Mark a transaction as canceled/refunded and restore stock.

        Raises ConflictError (409) if the transaction was already canceled.
        """
        validated_id = validators.validate_identifier(transaction_id, 'id')
        try:
            return self.transaction_dao.cancel_and_restore_stock(validated_id)
        except DataNotFoundError as exc:
            raise ResourceNotFoundError(str(exc)) from exc
        except DataConflictError as exc:
            raise ConflictError(str(exc)) from exc
