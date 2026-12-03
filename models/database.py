"""SQLite database connection management and schema initialization."""

from __future__ import annotations

import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class Database:
    """Manages SQLite connections, transactions, and schema initialization."""

    def __init__(self, database_path: str) -> None:
        """Initialize the database wrapper for a file path or ':memory:'."""
        self.database_path = database_path
        self._lock = threading.RLock()
        self._memory_conn: sqlite3.Connection | None = None

    def _create_connection(self) -> sqlite3.Connection:
        """Create and configure a SQLite connection with foreign keys enabled."""
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(
            self.database_path,
            timeout=10.0,
            isolation_level=None,
            check_same_thread=False,
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Yield a configured SQLite connection, closing file connections on exit."""
        if self.database_path == ":memory:":
            with self._lock:
                if self._memory_conn is None:
                    self._memory_conn = self._create_connection()
                yield self._memory_conn
            return

        conn = self._create_connection()
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def transaction(self, *, immediate: bool = False) -> Iterator[sqlite3.Connection]:
        """Run operations inside an explicit atomic SQLite transaction."""
        begin_stmt = "BEGIN IMMEDIATE" if immediate else "BEGIN"
        with self._lock, self.connect() as conn:
            conn.execute(begin_stmt)
            try:
                yield conn
            except Exception:
                conn.execute("ROLLBACK")
                raise
            else:
                conn.execute("COMMIT")

    def init_schema(self) -> None:
        """Create required database tables if they do not already exist."""
        with self.transaction(immediate=True) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS items (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    quantity INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS customers (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone_number TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS transactions (
                    id TEXT PRIMARY KEY,
                    customer_id TEXT NULL,
                    total_amount REAL NOT NULL,
                    canceled INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS transaction_items (
                    row_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_id TEXT NOT NULL,
                    item_id TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    sale_price REAL NOT NULL,
                    FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE CASCADE
                )
                """
            )

    def close(self) -> None:
        """Close the shared in-memory connection if present."""
        with self._lock:
            if self._memory_conn is not None:
                self._memory_conn.close()
                self._memory_conn = None
