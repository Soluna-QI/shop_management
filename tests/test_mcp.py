"""Tests for the FastMCP server in mcp.py."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest


def test_mcp_server_registers_example_tool(tmp_path: Path) -> None:
    """Smoke test: verify FastMCP server initializes and exposes list_items."""
    pytest.importorskip("fastmcp")
    from mcp import create_mcp_server

    server = create_mcp_server(database_path=str(tmp_path / "mcp_shop.sqlite3"))
    tools = asyncio.run(server.list_tools())
    tool_names = {tool.name for tool in tools}
    assert "list_items" in tool_names


# TODO: Add tests calling each MCP tool (create_item, create_transaction, cancel_transaction, etc.)
@pytest.mark.skip(reason="TODO: implement after adding all MCP tools in mcp.py")
def test_mcp_tools_workflow(tmp_path: Path) -> None:
    """Verify end-to-end MCP tool calls."""
    _ = tmp_path
