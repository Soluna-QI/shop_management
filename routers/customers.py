"""REST endpoints for customers."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status

from models.dto import CustomerCreateDTO, CustomerDTO, CustomerUpdateDTO
from routers.dependencies import get_customer_service
from services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=list[CustomerDTO], status_code=status.HTTP_200_OK)
def list_customers(
    name: str | None = Query(default=None),
    email: str | None = Query(default=None),
    service: CustomerService = Depends(get_customer_service),  # noqa: B008
) -> list[CustomerDTO]:
    """List all customers with optional name or email filters."""
    # TODO: Return service.list_customers(name=name, email=email)


    return service.list_customers(name=name, email=email)
    # raise NotImplementedError("TODO: implement GET /customers")


@router.get("/{customer_id}", response_model=CustomerDTO, status_code=status.HTTP_200_OK)
def get_customer(
    customer_id: str,
    service: CustomerService = Depends(get_customer_service),  # noqa: B008
) -> CustomerDTO:
    """Retrieve a specific customer by id."""
    # TODO: Return service.get_customer(customer_id)


    return service.get_customer(customer_id = customer_id)
    # raise NotImplementedError("TODO: implement GET /customers/{customer_id}")


@router.post("", response_model=CustomerDTO, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreateDTO,
    service: CustomerService = Depends(get_customer_service),  # noqa: B008
) -> CustomerDTO:
    """Add a new customer."""
    # TODO: Return service.create_customer(payload)

    return service.create_customer(payload = payload)
    # raise NotImplementedError("TODO: implement POST /customers")


@router.put("/{customer_id}", response_model=CustomerDTO, status_code=status.HTTP_200_OK)
def update_customer(
    customer_id: str,
    payload: CustomerUpdateDTO,
    service: CustomerService = Depends(get_customer_service),  # noqa: B008
) -> CustomerDTO:
    """Update an existing customer."""
    # TODO: Return service.update_customer(customer_id, payload)

    return service.update_customer(customer_id = customer_id, payload = payload)
    # raise NotImplementedError("TODO: implement PUT /customers/{customer_id}")
