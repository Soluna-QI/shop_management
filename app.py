"""FastAPI application factory, exception handling, and server entry point."""

from __future__ import annotations

import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from models.dao import CustomerDAO, ItemDAO, TransactionDAO
from models.database import Database
from models.dto import ErrorResponseDTO
from routers import customers_router, items_router, transactions_router
from services.customer_service import CustomerService
from services.exceptions import ConflictError, ResourceNotFoundError, ShopValidationError
from services.item_service import ItemService
from services.transaction_service import TransactionService

DEFAULT_PORT = 8000
DEFAULT_DATABASE_PATH = str(Path(__file__).resolve().parent / "shop.sqlite3")


def create_app(database_path: str | None = None) -> FastAPI:
    """Create and configure the Shop Management FastAPI application."""
    resolved_db_path = database_path or os.environ.get("DATABASE_PATH") or DEFAULT_DATABASE_PATH

    application = FastAPI(
        title="Shop Management REST Service",
        version="0.1.0",
    )

    db = Database(resolved_db_path)
    db.init_schema()

    item_dao = ItemDAO(db)
    customer_dao = CustomerDAO(db)
    transaction_dao = TransactionDAO(db)

    application.state.db = db
    application.state.item_service = ItemService(item_dao)
    application.state.customer_service = CustomerService(customer_dao)
    application.state.transaction_service = TransactionService(
        transaction_dao=transaction_dao,
        item_dao=item_dao,
        customer_dao=customer_dao,
    )

    _register_exception_handlers(application)

    application.include_router(items_router)
    application.include_router(transactions_router)
    application.include_router(customers_router)

    return application


def _register_exception_handlers(application: FastAPI) -> None:
    """Map validation, domain, and unexpected server errors to clean HTTP responses."""

    @application.exception_handler(RequestValidationError)
    async def handle_request_validation_error(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        # Override FastAPI's default 422 so invalid inputs return 400 Bad Request as required.
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDTO(detail=f"Invalid input data: {exc.errors()}").model_dump(),
        )

    @application.exception_handler(ShopValidationError)
    async def handle_shop_validation_error(
        _request: Request,
        exc: ShopValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDTO(detail=str(exc)).model_dump(),
        )

    @application.exception_handler(ResourceNotFoundError)
    async def handle_not_found_error(
        _request: Request,
        exc: ResourceNotFoundError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDTO(detail=str(exc)).model_dump(),
        )

    @application.exception_handler(ConflictError)
    async def handle_conflict_error(
        _request: Request,
        exc: ConflictError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=ErrorResponseDTO(detail=str(exc)).model_dump(),
        )

    @application.exception_handler(Exception)
    async def handle_unexpected_error(
        _request: Request,
        _exc: Exception,
    ) -> JSONResponse:
        # Return a generic message without exposing internal stack traces or file paths.
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDTO(detail="Internal server error").model_dump(),
        )


app = create_app()


def main() -> None:
    """Run the Uvicorn HTTP server using PORT and DATABASE_PATH environment variables."""
    port_raw = os.environ.get("PORT", str(DEFAULT_PORT))
    port = int(port_raw)
    uvicorn.run(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
