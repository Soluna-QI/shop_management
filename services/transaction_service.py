"""Business logic service for sales transactions and cancellations."""

from __future__ import annotations

from decimal import Decimal
import uuid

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
        # TODO:
        # 1. Validate payload.items (non-empty, valid itemId, quantity > 0, salePrice > 0).
        # 2. If payload.customerId is provided, validate it.
        # 3. Aggregate quantities per itemId (handles duplicate items in one checkout!).
        # 4. Calculate exact totalAmount (tip: use decimal.Decimal to avoid float rounding drift).
        # 5. Call self.transaction_dao.create_sale(...) and translate DAO exceptions:
        #    - DataNotFoundError -> ResourceNotFoundError (404)
        #    - DataValidationError -> ShopValidationError (400)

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

        
        # raise NotImplementedError("TODO: implement TransactionService.create_transaction")

    def get_transaction(self, transaction_id: str) -> TransactionDTO:
        """Retrieve a transaction by id or raise ResourceNotFoundError."""
        # TODO: Validate transaction_id, call transaction_dao.get_by_id, raise 404 if None.

        validated_id = validators.validate_identifier(transaction_id, 'id')
        transaction = self.transaction_dao.get_by_id(validated_id)

        if transaction is None:
            raise ResourceNotFoundError(f'Transaction {transaction_id} not found')
        return transaction
    
        # raise NotImplementedError("TODO: implement TransactionService.get_transaction")

    def list_transactions(self, *, canceled: bool | None = None) -> list[TransactionDTO]:
        """List all transactions, optionally filtered by cancellation status."""
        # TODO: Return self.transaction_dao.list_all(canceled=canceled).

        return self.transaction_dao.list_all(canceled = canceled)
        # raise NotImplementedError("TODO: implement TransactionService.list_transactions")

    def cancel_transaction(self, transaction_id: str) -> TransactionDTO:
        """Mark a transaction as canceled/refunded and restore stock.

        Raises ConflictError (409) if the transaction was already canceled.
        """
        # TODO:
        # 1. Validate transaction_id.
        # 2. Call self.transaction_dao.cancel_and_restore_stock(transaction_id).
        # 3. Translate DataNotFoundError -> ResourceNotFoundError (404)
        #    and DataConflictError -> ConflictError (409).

        validated_id = validators.validate_identifier(transaction_id, 'id')
        try:
            return self.transaction_dao.cancel_and_restore_stock(validated_id)
        except DataNotFoundError as exc:
            raise ResourceNotFoundError(str(exc)) from exc
        except DataConflictError as exc:
            raise ConflictError(str(exc)) from exc

        # raise NotImplementedError("TODO: implement TransactionService.cancel_transaction")
