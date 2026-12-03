"""FastAPI dependency helpers for accessing application services."""

from __future__ import annotations

from fastapi import Request

from services.customer_service import CustomerService
from services.item_service import ItemService
from services.transaction_service import TransactionService


def get_item_service(request: Request) -> ItemService:
    """Retrieve the configured ItemService from FastAPI app state."""
    return request.app.state.item_service


def get_transaction_service(request: Request) -> TransactionService:
    """Retrieve the configured TransactionService from FastAPI app state."""
    return request.app.state.transaction_service


def get_customer_service(request: Request) -> CustomerService:
    """Retrieve the configured CustomerService from FastAPI app state."""
    return request.app.state.customer_service
