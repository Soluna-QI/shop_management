"""Shared pytest fixtures for service unit tests and FastAPI integration tests."""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

# Avoid creating a default shop.sqlite3 file inside the repo during pytest collection.
os.environ.setdefault(
    "DATABASE_PATH",
    str(Path(tempfile.gettempdir()) / "shop_management_pytest_default.sqlite3"),
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import create_app  # noqa: E402
from models.dao import CustomerDAO, ItemDAO, TransactionDAO  # noqa: E402
from models.database import Database  # noqa: E402
from services.customer_service import CustomerService  # noqa: E402
from services.item_service import ItemService  # noqa: E402
from services.transaction_service import TransactionService  # noqa: E402


@pytest.fixture
def db(tmp_path: Path) -> Iterator[Database]:
    """Provide an initialized temporary SQLite Database instance for each test."""
    database = Database(str(tmp_path / "test_shop.sqlite3"))
    database.init_schema()
    yield database
    database.close()


@pytest.fixture
def item_service(db: Database) -> ItemService:
    """Provide an ItemService wired to the temporary database."""
    return ItemService(ItemDAO(db))


@pytest.fixture
def customer_service(db: Database) -> CustomerService:
    """Provide a CustomerService wired to the temporary database."""
    return CustomerService(CustomerDAO(db))


@pytest.fixture
def transaction_service(db: Database) -> TransactionService:
    """Provide a TransactionService wired to the temporary database."""
    return TransactionService(
        transaction_dao=TransactionDAO(db),
        item_dao=ItemDAO(db),
        customer_dao=CustomerDAO(db),
    )


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    """Provide a FastAPI TestClient configured with an isolated temporary SQLite file."""
    test_app = create_app(database_path=str(tmp_path / "api_shop.sqlite3"))
    with TestClient(test_app) as test_client:
        yield test_client
