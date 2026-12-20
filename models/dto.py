"""Data Transfer Objects (DTOs) shared across router, service, and MCP layers."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator


def _reject_bool(value: Any) -> Any:
    """Reject boolean inputs before Pydantic coerces them to int or float."""
    if isinstance(value, bool):
        raise ValueError("Boolean values are not valid numeric inputs")
    return value


NumericFloat = Annotated[float, BeforeValidator(_reject_bool)]
NumericInt = Annotated[int, BeforeValidator(_reject_bool)]


class ItemCreateDTO(BaseModel):
    """Input DTO for adding a new product to inventory."""

    id: str | None = None
    name: str
    price: NumericFloat
    quantity: NumericInt


class ItemUpdateDTO(BaseModel):
    """Input DTO for updating an existing product in inventory."""

    id: str | None = None
    name: str
    price: NumericFloat
    quantity: NumericInt


class ItemDTO(BaseModel):
    """Output DTO representing a product in inventory."""

    id: str
    name: str
    price: float
    quantity: int


class TransactionItemCreateDTO(BaseModel):
    """Input DTO for a line item in a new sale transaction."""

    itemId: str
    quantity: NumericInt
    salePrice: NumericFloat


class TransactionCreateDTO(BaseModel):
    """Input DTO for recording a new sale transaction."""

    items: list[TransactionItemCreateDTO]
    customerId: str | None = None


class TransactionItemDTO(BaseModel):
    """Output DTO for a line item in a recorded transaction."""

    itemId: str
    quantity: int
    salePrice: float


class TransactionDTO(BaseModel):
    """Output DTO representing a recorded sale transaction."""

    id: str
    items: list[TransactionItemDTO]
    totalAmount: float
    customerId: str | None = None
    canceled: bool


class CustomerCreateDTO(BaseModel):
    """Input DTO for registering a new customer."""

    name: str
    email: str
    phoneNumber: str


class CustomerUpdateDTO(BaseModel):
    """Input DTO for updating an existing customer."""

    name: str
    email: str
    phoneNumber: str


class CustomerDTO(BaseModel):
    """Output DTO representing a customer."""

    id: str
    name: str
    email: str
    phoneNumber: str


class ErrorResponseDTO(BaseModel):
    """Standard JSON error payload."""

    detail: str
