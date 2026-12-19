"""REST endpoints for sales transactions and cancellations."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status

from models.dto import TransactionCreateDTO, TransactionDTO
from routers.dependencies import get_transaction_service
from services.transaction_service import TransactionService

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=list[TransactionDTO], status_code=status.HTTP_200_OK)
def list_transactions(
    canceled: bool | None = Query(default=None),
    service: TransactionService = Depends(get_transaction_service),  # noqa: B008
) -> list[TransactionDTO]:
    """List all transactions with optional cancellation status filter."""
    return service.list_transactions(canceled = canceled)


@router.get("/{transaction_id}", response_model=TransactionDTO, status_code=status.HTTP_200_OK)
def get_transaction(
    transaction_id: str,
    service: TransactionService = Depends(get_transaction_service),  # noqa: B008
) -> TransactionDTO:
    """Retrieve a specific transaction by id."""
    return service.get_transaction(transaction_id = transaction_id)


@router.post("", response_model=TransactionDTO, status_code=status.HTTP_201_CREATED)
def create_transaction(
    payload: TransactionCreateDTO,
    service: TransactionService = Depends(get_transaction_service),  # noqa: B008
) -> TransactionDTO:
    """Record a new sale transaction."""
    return service.create_transaction(payload = payload)


@router.post(
    "/{transaction_id}/cancellation",
    response_model=TransactionDTO,
    status_code=status.HTTP_200_OK,
)
def cancel_transaction(
    transaction_id: str,
    service: TransactionService = Depends(get_transaction_service),  # noqa: B008
) -> TransactionDTO:
    """Mark a transaction as canceled/refunded (returns 409 if already canceled)."""
    return service.cancel_transaction(transaction_id = transaction_id)
