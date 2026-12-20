"""Data Access Objects (DAOs) encapsulating all SQLite persistence operations."""

from __future__ import annotations

import sqlite3
from collections import defaultdict

from models.database import Database
from models.dto import CustomerDTO, ItemDTO, TransactionDTO, TransactionItemDTO


class DataAccessError(Exception):
    """Base error raised by the DAO layer."""


class DataNotFoundError(DataAccessError):
    """Raised when a required record does not exist in the database."""


class DataConflictError(DataAccessError):
    """Raised on uniqueness or state-transition conflict in storage."""


class DataValidationError(DataAccessError):
    """Raised when persisted state constraints prevent an operation."""


class ItemDAO:
    """Data Access Object for inventory items."""

    def __init__(self, db: Database) -> None:
        self.db = db

    @staticmethod
    def _row_to_dto(row: sqlite3.Row) -> ItemDTO:
        return ItemDTO(
            id=str(row["id"]),
            name=str(row["name"]),
            price=float(row["price"]),
            quantity=int(row["quantity"]),
        )

    def create(self, item: ItemDTO) -> ItemDTO:
        """Persist a new product record."""
        try:
            with self.db.transaction() as conn:
                conn.execute(
                    "INSERT INTO items (id, name, price, quantity) VALUES (?, ?, ?, ?)",
                    (item.id, item.name, item.price, item.quantity),
                )
        except sqlite3.IntegrityError as exc:
            raise DataConflictError(f"Item with id '{item.id}' already exists") from exc
        return item

    def get_by_id(self, item_id: str) -> ItemDTO | None:
        """Fetch a product by its unique identifier."""
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT id, name, price, quantity FROM items WHERE id = ?",
                (item_id,),
            ).fetchone()
        return self._row_to_dto(row) if row is not None else None

    def list_all(
        self,
        *,
        quantity: int | None = None,
        min_quantity: int | None = None,
        max_quantity: int | None = None,
    ) -> list[ItemDTO]:
        """List inventory products with optional stock quantity filters."""
        clauses: list[str] = []
        params: list[int] = []
        if quantity is not None:
            clauses.append("quantity = ?")
            params.append(quantity)
        if min_quantity is not None:
            clauses.append("quantity >= ?")
            params.append(min_quantity)
        if max_quantity is not None:
            clauses.append("quantity <= ?")
            params.append(max_quantity)

        sql = "SELECT id, name, price, quantity FROM items"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY rowid ASC"

        with self.db.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_dto(row) for row in rows]

    def update(self, item: ItemDTO) -> ItemDTO | None:
        """Update an existing product record; returns None if it does not exist."""
        with self.db.transaction() as conn:
            cursor = conn.execute(
                "UPDATE items SET name = ?, price = ?, quantity = ? WHERE id = ?",
                (item.name, item.price, item.quantity, item.id),
            )
            if cursor.rowcount == 0:
                return None
        return item

    def delete(self, item_id: str) -> bool:
        """Delete a product record by id; returns True if deleted."""
        with self.db.transaction() as conn:
            cursor = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
            return cursor.rowcount > 0


class CustomerDAO:
    """Data Access Object for customers."""

    def __init__(self, db: Database) -> None:
        self.db = db

    @staticmethod
    def _row_to_dto(row: sqlite3.Row) -> CustomerDTO:
        return CustomerDTO(
            id=str(row["id"]),
            name=str(row["name"]),
            email=str(row["email"]),
            phoneNumber=str(row["phone_number"]),
        )

    def create(self, customer: CustomerDTO) -> CustomerDTO:
        """Persist a new customer record."""
        try:
            with self.db.transaction() as conn:
                conn.execute(
                    "INSERT INTO customers (id, name, email, phone_number) VALUES (?, ?, ?, ?)",
                    (customer.id, customer.name, customer.email, customer.phoneNumber),
                )
        except sqlite3.IntegrityError as exc:
            raise DataConflictError(f"Customer with id '{customer.id}' already exists") from exc
        return customer

    def get_by_id(self, customer_id: str) -> CustomerDTO | None:
        """Fetch a customer by id."""
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT id, name, email, phone_number FROM customers WHERE id = ?",
                (customer_id,),
            ).fetchone()
        return self._row_to_dto(row) if row is not None else None

    def list_all(
        self,
        *,
        name: str | None = None,
        email: str | None = None,
    ) -> list[CustomerDTO]:
        """List customers with optional case-insensitive name or email filters."""
        clauses: list[str] = []
        params: list[str] = []
        if name is not None:
            clauses.append("LOWER(name) LIKE ?")
            params.append(f"%{name.lower()}%")
        if email is not None:
            clauses.append("LOWER(email) LIKE ?")
            params.append(f"%{email.lower()}%")

        sql = "SELECT id, name, email, phone_number FROM customers"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY rowid ASC"

        with self.db.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_dto(row) for row in rows]

    def update(self, customer: CustomerDTO) -> CustomerDTO | None:
        """Update an existing customer; returns None if not found."""
        with self.db.transaction() as conn:
            cursor = conn.execute(
                "UPDATE customers SET name = ?, email = ?, phone_number = ? WHERE id = ?",
                (customer.name, customer.email, customer.phoneNumber, customer.id),
            )
            if cursor.rowcount == 0:
                return None
        return customer


class TransactionDAO:
    """Data Access Object for sales transactions and line items."""

    def __init__(self, db: Database) -> None:
        self.db = db

    @staticmethod
    def _assemble_transactions(
        tx_rows: list[sqlite3.Row],
        item_rows: list[sqlite3.Row],
    ) -> list[TransactionDTO]:
        grouped_items: dict[str, list[TransactionItemDTO]] = defaultdict(list)
        for item_row in item_rows:
            tx_id = str(item_row["transaction_id"])
            grouped_items[tx_id].append(
                TransactionItemDTO(
                    itemId=str(item_row["item_id"]),
                    quantity=int(item_row["quantity"]),
                    salePrice=float(item_row["sale_price"]),
                )
            )

        return [
            TransactionDTO(
                id=str(row["id"]),
                items=grouped_items[str(row["id"])],
                totalAmount=float(row["total_amount"]),
                customerId=str(row["customer_id"]) if row["customer_id"] is not None else None,
                canceled=bool(row["canceled"]),
            )
            for row in tx_rows
        ]

    def create_sale(
        self,
        *,
        transaction_id: str,
        items: list[TransactionItemDTO],
        total_amount: float,
        customer_id: str | None,
        stock_deductions: dict[str, int],
    ) -> TransactionDTO:
        """Atomically verify stock/customer, deduct inventory, and insert the transaction."""
        with self.db.transaction(immediate=True) as conn:
            if customer_id is not None:
                customer_row = conn.execute(
                    "SELECT 1 FROM customers WHERE id = ?",
                    (customer_id,),
                ).fetchone()
                if customer_row is None:
                    raise DataNotFoundError(f"Customer '{customer_id}' not found")

            for item_id, required_qty in stock_deductions.items():
                item_row = conn.execute(
                    "SELECT quantity FROM items WHERE id = ?",
                    (item_id,),
                ).fetchone()
                if item_row is None:
                    raise DataNotFoundError(f"Item '{item_id}' not found")
                available = int(item_row["quantity"])
                if available < required_qty:
                    raise DataValidationError(
                        f"Insufficient stock for item '{item_id}': "
                        f"available {available}, requested {required_qty}"
                    )

            for item_id, required_qty in stock_deductions.items():
                conn.execute(
                    "UPDATE items SET quantity = quantity - ? WHERE id = ?",
                    (required_qty, item_id),
                )

            conn.execute(
                """
                INSERT INTO transactions (id, customer_id, total_amount, canceled)
                VALUES (?, ?, ?, 0)
                """,
                (transaction_id, customer_id, total_amount),
            )
            conn.executemany(
                """
                INSERT INTO transaction_items (transaction_id, item_id, quantity, sale_price)
                VALUES (?, ?, ?, ?)
                """,
                [(transaction_id, item.itemId, item.quantity, item.salePrice) for item in items],
            )

        return TransactionDTO(
            id=transaction_id,
            items=items,
            totalAmount=total_amount,
            customerId=customer_id,
            canceled=False,
        )

    def get_by_id(self, transaction_id: str) -> TransactionDTO | None:
        """Fetch a single transaction with all line items."""
        with self.db.connect() as conn:
            tx_row = conn.execute(
                "SELECT id, customer_id, total_amount, canceled FROM transactions WHERE id = ?",
                (transaction_id,),
            ).fetchone()
            if tx_row is None:
                return None
            item_rows = conn.execute(
                """
                SELECT transaction_id, item_id, quantity, sale_price
                FROM transaction_items
                WHERE transaction_id = ?
                ORDER BY row_id ASC
                """,
                (transaction_id,),
            ).fetchall()
        return self._assemble_transactions([tx_row], item_rows)[0]

    def list_all(self, *, canceled: bool | None = None) -> list[TransactionDTO]:
        """List all transactions with optional cancellation status filter."""
        sql = "SELECT id, customer_id, total_amount, canceled FROM transactions"
        params: list[int] = []
        if canceled is not None:
            sql += " WHERE canceled = ?"
            params.append(1 if canceled else 0)
        sql += " ORDER BY rowid ASC"

        with self.db.connect() as conn:
            tx_rows = conn.execute(sql, params).fetchall()
            if not tx_rows:
                return []
            tx_ids = [str(row["id"]) for row in tx_rows]
            placeholders = ", ".join("?" for _ in tx_ids)
            item_rows = conn.execute(
                f"""
                SELECT transaction_id, item_id, quantity, sale_price
                FROM transaction_items
                WHERE transaction_id IN ({placeholders})
                ORDER BY row_id ASC
                """,
                tx_ids,
            ).fetchall()
        return self._assemble_transactions(tx_rows, item_rows)

    def cancel_and_restore_stock(self, transaction_id: str) -> TransactionDTO:
        """Atomically mark a transaction canceled and restore item stock."""
        with self.db.transaction(immediate=True) as conn:
            tx_row = conn.execute(
                "SELECT id, customer_id, total_amount, canceled FROM transactions WHERE id = ?",
                (transaction_id,),
            ).fetchone()
            if tx_row is None:
                raise DataNotFoundError(f"Transaction '{transaction_id}' not found")
            if bool(tx_row["canceled"]):
                raise DataConflictError(f"Transaction '{transaction_id}' is already canceled")

            item_rows = conn.execute(
                """
                SELECT transaction_id, item_id, quantity, sale_price
                FROM transaction_items
                WHERE transaction_id = ?
                ORDER BY row_id ASC
                """,
                (transaction_id,),
            ).fetchall()

            restore_totals: dict[str, int] = defaultdict(int)
            for item_row in item_rows:
                restore_totals[str(item_row["item_id"])] += int(item_row["quantity"])

            for item_id, qty in restore_totals.items():
                conn.execute(
                    "UPDATE items SET quantity = quantity + ? WHERE id = ?",
                    (qty, item_id),
                )

            conn.execute(
                "UPDATE transactions SET canceled = 1 WHERE id = ?",
                (transaction_id,),
            )

            updated_row = conn.execute(
                "SELECT id, customer_id, total_amount, canceled FROM transactions WHERE id = ?",
                (transaction_id,),
            ).fetchone()
            assert updated_row is not None

        return self._assemble_transactions([updated_row], item_rows)[0]
