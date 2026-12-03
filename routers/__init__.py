"""FastAPI endpoint routers for items, transactions, and customers."""

from routers.customers import router as customers_router
from routers.items import router as items_router
from routers.transactions import router as transactions_router

__all__ = ["customers_router", "items_router", "transactions_router"]
