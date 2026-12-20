"""Shared pytest fixtures for service unit tests and FastAPI integration tests."""

from __future__ import annotations

import asyncio
import json
import os
import tempfile
from collections.abc import Iterator, MutableMapping
from pathlib import Path
from typing import Any
from urllib.parse import urlencode, urlsplit

# Avoid creating a default shop.sqlite3 file inside the repo during pytest collection.
os.environ.setdefault(
    "DATABASE_PATH",
    str(Path(tempfile.gettempdir()) / "shop_management_pytest_default.sqlite3"),
)

import pytest  # noqa: E402
from fastapi import FastAPI  # noqa: E402

from app import create_app  # noqa: E402
from models.dao import CustomerDAO, ItemDAO, TransactionDAO  # noqa: E402
from models.database import Database  # noqa: E402
from services.customer_service import CustomerService  # noqa: E402
from services.item_service import ItemService  # noqa: E402
from services.transaction_service import TransactionService  # noqa: E402


class SimpleResponse:
    """Minimal HTTP response returned by SimpleTestClient."""

    def __init__(self, status_code: int, body: bytes) -> None:
        self.status_code = status_code
        self._body = body

    @property
    def text(self) -> str:
        """Decode response body as UTF-8 text."""
        return self._body.decode("utf-8")

    def json(self) -> Any:
        """Parse response body as JSON."""
        return json.loads(self.text)


class SimpleTestClient:
    """In-process ASGI test client using only Python's standard library (no httpx/httpx2)."""

    def __init__(self, app: FastAPI, *, raise_server_exceptions: bool = True) -> None:
        self.app = app
        self.raise_server_exceptions = raise_server_exceptions

    def __enter__(self) -> SimpleTestClient:
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: Any = None,
    ) -> SimpleResponse:
        """Send an HTTP request directly to the FastAPI ASGI app."""
        parsed = urlsplit(path)
        query_parts: list[str] = []
        if parsed.query:
            query_parts.append(parsed.query)
        if params:
            normalized_params: dict[str, str] = {}
            for key, value in params.items():
                if value is None:
                    continue
                if isinstance(value, bool):
                    normalized_params[key] = "true" if value else "false"
                else:
                    normalized_params[key] = str(value)
            if normalized_params:
                query_parts.append(urlencode(normalized_params))
        query_string = "&".join(query_parts).encode("utf-8")

        raw_body = b""
        headers: list[tuple[bytes, bytes]] = [(b"host", b"testserver")]
        if json_body is not None:
            raw_body = json.dumps(json_body).encode("utf-8")
            headers.append((b"content-type", b"application/json"))
            headers.append((b"content-length", str(len(raw_body)).encode("ascii")))

        scope: dict[str, Any] = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": method.upper(),
            "scheme": "http",
            "path": parsed.path,
            "raw_path": parsed.path.encode("utf-8"),
            "query_string": query_string,
            "root_path": "",
            "headers": headers,
            "client": ("127.0.0.1", 12345),
            "server": ("testserver", 80),
        }

        status_code = 500
        body_chunks: list[bytes] = []
        body_sent = False

        async def receive() -> dict[str, Any]:
            nonlocal body_sent
            if not body_sent:
                body_sent = True
                return {"type": "http.request", "body": raw_body, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(message: MutableMapping[str, Any]) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = int(message["status"])
            elif message["type"] == "http.response.body":
                chunk = message.get("body", b"")
                if chunk:
                    body_chunks.append(chunk)

        async def run_asgi() -> None:
            try:
                await self.app(scope, receive, send)
            except Exception:
                if self.raise_server_exceptions:
                    raise

        asyncio.run(run_asgi())
        return SimpleResponse(status_code=status_code, body=b"".join(body_chunks))

    def get(self, path: str, *, params: dict[str, Any] | None = None) -> SimpleResponse:
        """Send an HTTP GET request."""
        return self.request("GET", path, params=params)

    def post(
        self,
        path: str,
        *,
        json: Any = None,
        params: dict[str, Any] | None = None,
    ) -> SimpleResponse:
        """Send an HTTP POST request."""
        return self.request("POST", path, params=params, json_body=json)

    def put(
        self,
        path: str,
        *,
        json: Any = None,
        params: dict[str, Any] | None = None,
    ) -> SimpleResponse:
        """Send an HTTP PUT request."""
        return self.request("PUT", path, params=params, json_body=json)

    def delete(self, path: str, *, params: dict[str, Any] | None = None) -> SimpleResponse:
        """Send an HTTP DELETE request."""
        return self.request("DELETE", path, params=params)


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
def client(tmp_path: Path) -> Iterator[SimpleTestClient]:
    """Provide an in-process ASGI test client with an isolated temporary SQLite file."""
    test_app = create_app(database_path=str(tmp_path / "api_shop.sqlite3"))
    with SimpleTestClient(test_app) as test_client:
        yield test_client
