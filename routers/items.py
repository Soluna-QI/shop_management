"""REST endpoints for inventory items."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response, status

from models.dto import ItemCreateDTO, ItemDTO, ItemUpdateDTO
from routers.dependencies import get_item_service
from services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["Items"])


@router.get("", response_model=list[ItemDTO], status_code=status.HTTP_200_OK)
def list_items(
    quantity: int | None = Query(default=None),
    min_quantity: int | None = Query(default=None),
    max_quantity: int | None = Query(default=None),
    service: ItemService = Depends(get_item_service),  # noqa: B008
) -> list[ItemDTO]:
    """List all products with optional quantity-in-stock filters."""
    # TODO: Call service.list_items(
    #     quantity=quantity, min_quantity=min_quantity, max_quantity=max_quantity
    # )

    return service.list_items(quantity = quantity, 
                              min_quantity = min_quantity, 
                              max_quantity = max_quantity
                              )
    # raise NotImplementedError("TODO: implement GET /items")


@router.get("/{item_id}", response_model=ItemDTO, status_code=status.HTTP_200_OK)
def get_item(
    item_id: str,
    service: ItemService = Depends(get_item_service),  # noqa: B008
) -> ItemDTO:
    """Retrieve a single product by id."""
    # TODO: Return service.get_item(item_id)

    return service.get_item(item_id = item_id)
    # raise NotImplementedError("TODO: implement GET /items/{item_id}")


@router.post("", response_model=ItemDTO, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ItemCreateDTO,
    service: ItemService = Depends(get_item_service),  # noqa: B008
) -> ItemDTO:
    """Add a new product to inventory."""
    # TODO: Return service.create_item(payload)

    return service.create_item(payload = payload)
    # raise NotImplementedError("TODO: implement POST /items")


@router.put("/{item_id}", response_model=ItemDTO, status_code=status.HTTP_200_OK)
def update_item(
    item_id: str,
    payload: ItemUpdateDTO,
    service: ItemService = Depends(get_item_service),  # noqa: B008
) -> ItemDTO:
    """Update an existing product in inventory."""
    # TODO: Return service.update_item(item_id, payload)

    return service.update_item(item_id = item_id, payload = payload)
    # raise NotImplementedError("TODO: implement PUT /items/{item_id}")


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: str,
    service: ItemService = Depends(get_item_service),  # noqa: B008
) -> Response:
    """Delete a product from inventory."""
    # TODO: Call service.delete_item(item_id) and return
    #       Response(status_code=status.HTTP_204_NO_CONTENT)

    service.delete_item(item_id = item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
    # raise NotImplementedError("TODO: implement DELETE /items/{item_id}")
