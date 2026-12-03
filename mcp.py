"""FastMCP server exposing Shop Management operations over Model Context Protocol.

Because this assignment requires the file to be named 'mcp.py' in the project root,
we load the installed 'mcp' distribution package cleanly so FastMCP's internal
imports (e.g. 'from mcp import ...' and 'from mcp.server... import ...') succeed
whether this file is executed directly ('python mcp.py') or imported ('import mcp').
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Any


def _bootstrap_external_mcp_package() -> ModuleType | None:
    """Load the installed 'mcp' package despite local mcp.py shadowing."""
    project_root = Path(__file__).resolve().parent
    external_paths = [p for p in sys.path if Path(p or ".").resolve() != project_root]
    spec = importlib.machinery.PathFinder.find_spec("mcp", external_paths)
    if spec is None or spec.loader is None or spec.submodule_search_locations is None:
        return None

    real_mcp = importlib.util.module_from_spec(spec)
    saved_self = sys.modules.get("mcp")
    sys.modules["mcp"] = real_mcp
    spec.loader.exec_module(real_mcp)

    if saved_self is not None and saved_self is not real_mcp:
        saved_self.__path__ = real_mcp.__path__
        sys.modules["mcp"] = saved_self

    return real_mcp


_REAL_MCP = _bootstrap_external_mcp_package()


def __getattr__(name: str) -> Any:
    """Delegate third-party 'from mcp import ...' lookups to the installed mcp package."""
    if _REAL_MCP is not None:
        return getattr(_REAL_MCP, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


from fastmcp import FastMCP  # noqa: E402
from fastmcp.exceptions import ToolError  # noqa: E402

from models.dao import CustomerDAO, ItemDAO, TransactionDAO  # noqa: E402
from models.database import Database  # noqa: E402
from services.customer_service import CustomerService  # noqa: E402
from services.exceptions import ShopError  # noqa: E402
from services.item_service import ItemService  # noqa: E402
from services.transaction_service import TransactionService  # noqa: E402

DEFAULT_DATABASE_PATH = str(Path(__file__).resolve().parent / "shop.sqlite3")


def create_mcp_server(database_path: str | None = None) -> FastMCP:
    """Create and configure the FastMCP server backed by the Shop Management service layer."""
    resolved_db_path = database_path or os.environ.get("DATABASE_PATH") or DEFAULT_DATABASE_PATH
    db = Database(resolved_db_path)
    db.init_schema()

    item_dao = ItemDAO(db)
    customer_dao = CustomerDAO(db)
    transaction_dao = TransactionDAO(db)

    item_service = ItemService(item_dao)
    customer_service = CustomerService(customer_dao)
    transaction_service = TransactionService(
        transaction_dao=transaction_dao,
        item_dao=item_dao,
        customer_dao=customer_dao,
    )

    server = FastMCP("Shop Management", mask_error_details=True)

    # Example tool showing how to delegate to the service layer and map domain errors:
    @server.tool
    def list_items(
        quantity: int | None = None,
        min_quantity: int | None = None,
        max_quantity: int | None = None,
    ) -> list[dict[str, object]]:
        """List all inventory products with optional stock quantity filters."""
        try:
            items = item_service.list_items(
                quantity=quantity,
                min_quantity=min_quantity,
                max_quantity=max_quantity,
            )
            return [item.model_dump() for item in items]
        except ShopError as exc:
            raise ToolError(str(exc)) from exc

    # TODO: Add the remaining MCP tools matching the REST endpoints:
    # - Items: get_item, create_item, update_item, delete_item
    # - Transactions: list_transactions, get_transaction, create_transaction, cancel_transaction
    # - Customers: list_customers, get_customer, create_customer, update_customer
    _ = (customer_service, transaction_service)

    return server


mcp = create_mcp_server()

if __name__ == "__main__":
    mcp.run()
