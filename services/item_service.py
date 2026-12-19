"""Business logic service for inventory items."""

from __future__ import annotations

import uuid

from models.dao import DataConflictError, ItemDAO
from models.dto import ItemCreateDTO, ItemDTO, ItemUpdateDTO
from services import validators
from services.exceptions import ConflictError, ResourceNotFoundError, ShopValidationError


class ItemService:
    """Service handling product inventory workflows."""

    def __init__(self, item_dao: ItemDAO) -> None:
        self.item_dao = item_dao

    def create_item(self, payload: ItemCreateDTO) -> ItemDTO:
        """Add a new product with optional custom barcode id or auto-generated uuid."""
        name = validators.validate_non_empty_text(payload.name, 'name')
        price = validators.validate_positive_price(payload.price, 'price')
        quantity = validators.validate_non_negative_quantity(payload.quantity, 'quantity')

        if payload.id is not None:
            id = validators.validate_identifier(payload.id, 'id')
        else:
            id = str(uuid.uuid4())

        item = ItemDTO(id = id, name = name, price = price, quantity = quantity)
        try:
            return self.item_dao.create(item)
        except DataConflictError as exc:
            raise ConflictError(str(exc)) from exc

    def get_item(self, item_id: str) -> ItemDTO:
        """Retrieve a single product by id or raise ResourceNotFoundError."""
        validated_id = validators.validate_identifier(item_id, 'id')

        item = self.item_dao.get_by_id(validated_id)
        if item is None:
            raise ResourceNotFoundError(f'Item {validated_id} not found')         
        return item

    def list_items(
        self,
        *,
        quantity: int | None = None,
        min_quantity: int | None = None,
        max_quantity: int | None = None,
    ) -> list[ItemDTO]:
        """List all products with optional quantity-in-stock filters."""
        validated_quantity, validated_min_quantity, validated_max_quantity = (
            validators.validate_stock_filter_range(
                quantity, min_quantity, max_quantity
            )
        )
        return self.item_dao.list_all(quantity = validated_quantity, 
                                      min_quantity = validated_min_quantity, 
                                      max_quantity = validated_max_quantity
                                      )

    def update_item(self, item_id: str, payload: ItemUpdateDTO) -> ItemDTO:
        """Update an existing product's name, price, and quantity."""
        validated_id = validators.validate_identifier(item_id, 'id')
        if payload.id is not None:
            payload_id = validators.validate_identifier(payload.id, 'id')
            if payload_id != validated_id:
                raise ShopValidationError('Item id in payload must match item_id')

        new_name = validators.validate_non_empty_text(payload.name, 'name')
        new_price = validators.validate_positive_price(payload.price, 'price')
        new_quantity = validators.validate_non_negative_quantity(payload.quantity, 'quantity')

        updated = self.item_dao.update(
            ItemDTO(id = validated_id,
                    name = new_name,
                    price = new_price,
                    quantity = new_quantity
            )
        )

        if updated is  None:
            raise ResourceNotFoundError('no an existing product record')
        return updated

    def delete_item(self, item_id: str) -> None:
        """Delete an existing product by id or raise ResourceNotFoundError."""
        validated_id = validators.validate_identifier(item_id, 'id')

        deleted = self.item_dao.delete(validated_id)

        if not deleted:
            raise ResourceNotFoundError(f'item {item_id} not found')
