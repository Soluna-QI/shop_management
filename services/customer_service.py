"""Business logic service for customers."""

from __future__ import annotations

from models.dao import CustomerDAO
from models.dto import CustomerCreateDTO, CustomerDTO, CustomerUpdateDTO


class CustomerService:
    """Service handling customer registration, updates, and filtering."""

    def __init__(self, customer_dao: CustomerDAO) -> None:
        self.customer_dao = customer_dao

    def create_customer(self, payload: CustomerCreateDTO) -> CustomerDTO:
        """Register a new customer with an auto-generated id."""
        # TODO:
        # 1. Validate name, email, phoneNumber.
        # 2. Generate unique id via str(uuid.uuid4()).
        # 3. Persist via self.customer_dao.create(...).
        raise NotImplementedError("TODO: implement CustomerService.create_customer")

    def get_customer(self, customer_id: str) -> CustomerDTO:
        """Retrieve a customer by id or raise ResourceNotFoundError."""
        # TODO: Validate customer_id, fetch from customer_dao, raise ResourceNotFoundError if None.
        raise NotImplementedError("TODO: implement CustomerService.get_customer")

    def list_customers(
        self,
        *,
        name: str | None = None,
        email: str | None = None,
    ) -> list[CustomerDTO]:
        """List customers with optional name or email filtering."""
        # TODO: Normalize optional filters and call self.customer_dao.list_all(...).
        raise NotImplementedError("TODO: implement CustomerService.list_customers")

    def update_customer(self, customer_id: str, payload: CustomerUpdateDTO) -> CustomerDTO:
        """Update an existing customer's details."""
        # TODO:
        # 1. Validate customer_id, name, email, phoneNumber.
        # 2. Persist via self.customer_dao.update(...); raise ResourceNotFoundError if None.
        raise NotImplementedError("TODO: implement CustomerService.update_customer")
