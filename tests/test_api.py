"""Integration tests for REST endpoints and HTTP status codes."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


def test_openapi_schema_loads(client: TestClient) -> None:
    """Smoke test: verify FastAPI app starts cleanly and exposes OpenAPI docs."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/items" in paths
    assert "/transactions" in paths
    assert "/customers" in paths


# TODO: Once routers and services are implemented, remove @pytest.mark.skip and test:
# - Items CRUD + filtering + 200/201/204/400/404/409
# - Transactions create/get/list/cancellation + 409 on double-cancel + 405 on PUT/DELETE
# - Customers create/get/list/update + filtering
# - 500 generic error handler without stack-trace leakage


@pytest.mark.skip(reason="TODO: implement after completing routers and services")
def test_items_workflow(client: TestClient) -> None:
    """Verify full items endpoint lifecycle."""
    _ = client
