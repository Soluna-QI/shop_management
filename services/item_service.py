"""Business logic service for inventory items."""

from __future__ import annotations

from models.dao import ItemDAO
from models.dto import ItemCreateDTO, ItemDTO, ItemUpdateDTO


class ItemService:
    """Service handling product inventory workflows."""

    def __init__(self, item_dao: ItemDAO) -> None:
        self.item_dao = item_dao

    def create_item(self, payload: ItemCreateDTO) -> ItemDTO:
        """Add a new product with optional custom barcode id or auto-generated uuid."""
        # TODO:
        # 1. Validate name, price, quantity (using services.validators).
        # 2. If payload.id is provided, validate it; otherwise generate str(uuid.uuid4()).
        # 3. Create ItemDTO and call self.item_dao.create(...).
        # 4. Translate DataConflictError -> ConflictError.
        raise NotImplementedError("TODO: implement ItemService.create_item")

    def get_item(self, item_id: str) -> ItemDTO:
        """Retrieve a single product by id or raise ResourceNotFoundError."""
        # TODO: Validate item_id, fetch from item_dao, raise ResourceNotFoundError if None.
        raise NotImplementedError("TODO: implement ItemService.get_item")

    def list_items(
        self,
        *,
        quantity: int | None = None,
        min_quantity: int | None = None,
        max_quantity: int | None = None,
    ) -> list[ItemDTO]:
        """List all products with optional quantity-in-stock filters."""
        # TODO: Validate filter range and call self.item_dao.list_all(...).
        raise NotImplementedError("TODO: implement ItemService.list_items")

    def update_item(self, item_id: str, payload: ItemUpdateDTO) -> ItemDTO:
        """Update an existing product's name, price, and quantity."""
        # TODO:
        # 1. Validate item_id and payload fields (if payload.id is given, match item_id).
        # 2. Call self.item_dao.update(...); raise ResourceNotFoundError if None.
        raise NotImplementedError("TODO: implement ItemService.update_item")

    def delete_item(self, item_id: str) -> None:
        """Delete an existing product by id or raise ResourceNotFoundError."""
        # TODO: Validate item_id, call self.item_dao.delete(...); raise 404 if False.
        raise NotImplementedError("TODO: implement ItemService.delete_item")
