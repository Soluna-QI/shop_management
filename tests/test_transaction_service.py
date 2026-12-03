"""Unit tests for TransactionService business logic."""

from __future__ import annotations

import pytest

from services.transaction_service import TransactionService

# TODO: Write at least 2 unit tests (1 success + 1 failure) for each state-changing method:
# - create_transaction (success: deducts stock, computes totalAmount, optional customerId;
#   failure: insufficient stock, empty items, unknown itemId/customerId)
# - cancel_transaction (success: marks canceled & restores stock;
#   failure: already canceled -> ConflictError, not found -> ResourceNotFoundError)


@pytest.mark.skip(reason="TODO: implement after completing services/transaction_service.py")
def test_create_transaction_success(transaction_service: TransactionService) -> None:
    """Verify recording a sale transaction succeeds."""
    _ = transaction_service


@pytest.mark.skip(reason="TODO: implement after completing services/transaction_service.py")
def test_cancel_transaction_conflict(transaction_service: TransactionService) -> None:
    """Verify canceling an already-canceled transaction raises ConflictError."""
    _ = transaction_service
