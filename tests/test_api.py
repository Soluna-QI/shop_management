"""Integration tests for REST endpoints and HTTP status codes."""

from __future__ import annotations

from pathlib import Path

from app import create_app
from tests.conftest import SimpleTestClient


def test_openapi_schema_loads(client: SimpleTestClient) -> None:
    """Smoke test: verify FastAPI app starts cleanly and exposes OpenAPI docs."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/items" in paths
    assert "/transactions" in paths
    assert "/customers" in paths


def test_items_workflow(client: SimpleTestClient) -> None:
    """Verify full items CRUD, filtering, and error status codes."""
    resp = client.post(
        "/items",
        json={"id": "sku-1", "name": "Mouse", "price": 25.0, "quantity": 5},
    )
    assert resp.status_code == 201
    assert resp.json()["id"] == "sku-1"

    # Duplicate id -> 409
    dup_resp = client.post(
        "/items",
        json={"id": "sku-1", "name": "Mouse", "price": 25.0, "quantity": 5},
    )
    assert dup_resp.status_code == 409

    # Invalid input -> 400 (not 422)
    bad_resp = client.post(
        "/items",
        json={"name": "Bad", "price": True, "quantity": 1},
    )
    assert bad_resp.status_code == 400

    client.post("/items", json={"id": "sku-2", "name": "Empty", "price": 10.0, "quantity": 0})

    all_resp = client.get("/items")
    assert all_resp.status_code == 200
    assert len(all_resp.json()) == 2

    zero_resp = client.get("/items", params={"quantity": 0})
    assert zero_resp.status_code == 200
    zero_data = zero_resp.json()
    assert len(zero_data) == 1
    assert zero_data[0]["id"] == "sku-2"

    range_resp = client.get("/items", params={"min_quantity": 1, "max_quantity": 10})
    assert range_resp.status_code == 200
    range_data = range_resp.json()
    assert len(range_data) == 1
    assert range_data[0]["id"] == "sku-1"

    bad_filter = client.get("/items", params={"min_quantity": 10, "max_quantity": 1})
    assert bad_filter.status_code == 400

    get_resp = client.get("/items/sku-1")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Mouse"

    missing_resp = client.get("/items/missing")
    assert missing_resp.status_code == 404

    update_resp = client.put(
        "/items/sku-1",
        json={"name": "Mouse Pro", "price": 35.0, "quantity": 8},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Mouse Pro"
    assert update_resp.json()["quantity"] == 8

    missing_update = client.put(
        "/items/missing",
        json={"name": "Ghost", "price": 10.0, "quantity": 1},
    )
    assert missing_update.status_code == 404

    del_resp = client.delete("/items/sku-1")
    assert del_resp.status_code == 204

    after_del = client.get("/items/sku-1")
    assert after_del.status_code == 404

    del_again = client.delete("/items/sku-1")
    assert del_again.status_code == 404


def test_customers_workflow(client: SimpleTestClient) -> None:
    """Verify customers create, get, list filtering, and update."""
    resp = client.post(
        "/customers",
        json={
            "name": "Alice Smith",
            "email": "Alice@Shop.COM",
            "phoneNumber": "+36 30 123 4567",
        },
    )
    assert resp.status_code == 201
    customer = resp.json()
    customer_id = customer["id"]
    assert customer["email"] == "alice@shop.com"

    get_resp = client.get(f"/customers/{customer_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Alice Smith"

    assert client.get("/customers/missing").status_code == 404
    missing_put = client.put(
        "/customers/missing",
        json={"name": "Missing", "email": "missing@example.com", "phoneNumber": "123"},
    )
    assert missing_put.status_code == 404

    by_name = client.get("/customers", params={"name": "alice"})
    assert by_name.status_code == 200
    assert len(by_name.json()) == 1

    by_email = client.get("/customers", params={"email": "shop.com"})
    assert by_email.status_code == 200
    assert len(by_email.json()) == 1

    update_resp = client.put(
        f"/customers/{customer_id}",
        json={
            "name": "Alice New",
            "email": "alice2@shop.com",
            "phoneNumber": "+36 30 999 8888",
        },
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Alice New"

    bad_resp = client.post(
        "/customers",
        json={"name": "Bad", "email": "not-email", "phoneNumber": "+36 30 123 4567"},
    )
    assert bad_resp.status_code == 400


def test_transactions_workflow(client: SimpleTestClient) -> None:
    """Verify transaction create, get, list, cancel, 409 conflict, and 405."""
    client.post("/items", json={"id": "p1", "name": "Laptop", "price": 1000.0, "quantity": 5})

    customer_resp = client.post(
        "/customers",
        json={"name": "Bob", "email": "bob@test.com", "phoneNumber": "+36 30 555 6666"},
    )
    customer_id = customer_resp.json()["id"]

    tx_items = [{"itemId": "p1", "quantity": 2, "salePrice": 900.0}]
    tx_resp = client.post(
        "/transactions",
        json={
            "customerId": customer_id,
            "items": tx_items,
        },
    )
    assert tx_resp.status_code == 201
    tx = tx_resp.json()
    tx_id = tx["id"]
    assert tx["items"] == tx_items
    assert tx["totalAmount"] == 1800.0
    assert tx["canceled"] is False

    # Stock should be deducted.
    item_after_sale = client.get("/items/p1").json()
    assert item_after_sale["quantity"] == 3

    get_tx = client.get(f"/transactions/{tx_id}")
    assert get_tx.status_code == 200
    assert client.get("/transactions/missing").status_code == 404

    active_list = client.get("/transactions", params={"canceled": False}).json()
    assert len(active_list) == 1

    # Insufficient stock -> 400
    low_stock = client.post(
        "/transactions",
        json={"items": [{"itemId": "p1", "quantity": 10, "salePrice": 900.0}]},
    )
    assert low_stock.status_code == 400

    # Cancel -> 200 and restore stock
    cancel_resp = client.post(f"/transactions/{tx_id}/cancellation")
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["canceled"] is True

    item_after_cancel = client.get("/items/p1").json()
    assert item_after_cancel["quantity"] == 5

    canceled_list = client.get("/transactions", params={"canceled": True}).json()
    assert len(canceled_list) == 1

    # Double cancel -> 409
    cancel_again = client.post(f"/transactions/{tx_id}/cancellation")
    assert cancel_again.status_code == 409

    # PUT and DELETE are not allowed on transactions -> 405
    put_resp = client.put(f"/transactions/{tx_id}", json={})
    assert put_resp.status_code == 405

    del_resp = client.delete(f"/transactions/{tx_id}")
    assert del_resp.status_code == 405


def test_internal_server_error(tmp_path: Path) -> None:
    """Unexpected exceptions should return 500 without leaking internal details."""
    test_app = create_app(database_path=str(tmp_path / "err_shop.sqlite3"))

    @test_app.get("/test-error")
    def raise_error() -> None:
        raise RuntimeError("secret error info")

    with SimpleTestClient(test_app, raise_server_exceptions=False) as err_client:
        resp = err_client.get("/test-error")

    assert resp.status_code == 500
    assert resp.json() == {"detail": "Internal server error"}
    assert "secret" not in resp.text
