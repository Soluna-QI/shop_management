"""Business logic service for customers."""

from __future__ import annotations

import uuid

from models.dao import CustomerDAO
from models.dto import CustomerCreateDTO, CustomerDTO, CustomerUpdateDTO
from services import validators
from services.exceptions import ResourceNotFoundError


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

        validated_name = validators.validate_non_empty_text(payload.name, 'name')
        validated_email = validators.validate_email(payload.email)
        validated_phoneNumber = validators.validate_phone_number(payload.phoneNumber)
        new_id = str(uuid.uuid4())

        created = self.customer_dao.create(
            CustomerDTO(
                id = new_id,
                name = validated_name,
                email = validated_email,
                phoneNumber = validated_phoneNumber 
            )
        )

        return created

        # raise NotImplementedError("TODO: implement CustomerService.create_customer")

    def get_customer(self, customer_id: str) -> CustomerDTO:
        """Retrieve a customer by id or raise ResourceNotFoundError."""
        # TODO: Validate customer_id, fetch from customer_dao, raise ResourceNotFoundError if None.

        validated_id = validators.validate_identifier(customer_id, 'id')
        fetched = self.customer_dao.get_by_id(validated_id)

        if fetched is None:
            raise ResourceNotFoundError(f'Customer {validated_id} not found')

        return fetched

        # raise NotImplementedError("TODO: implement CustomerService.get_customer")

    def list_customers(
        self,
        *,
        name: str | None = None,
        email: str | None = None,
    ) -> list[CustomerDTO]:
        """List customers with optional name or email filtering."""
        # TODO: Normalize optional filters and call self.customer_dao.list_all(...).

        normalized_name = name.strip() if name is not None else None
        normalized_email = email.strip().lower() if email is not None else None

        listed = self.customer_dao.list_all(name = normalized_name,
                                            email = normalized_email)

        return listed

        # raise NotImplementedError("TODO: implement CustomerService.list_customers")

    def update_customer(self, customer_id: str, payload: CustomerUpdateDTO) -> CustomerDTO:
        """Update an existing customer's details."""
        # TODO:
        # 1. Validate customer_id, name, email, phoneNumber.
        # 2. Persist via self.customer_dao.update(...); raise ResourceNotFoundError if None.

        validated_id = validators.validate_identifier(customer_id, 'id')
        validated_name = validators.validate_non_empty_text(payload.name, 'name')
        validated_email = validators.validate_email(payload.email)
        validated_phoneNumber = validators.validate_phone_number(payload.phoneNumber)

        updated = self.customer_dao.update(
            CustomerDTO(
                id = validated_id,
                name = validated_name,
                email = validated_email,
                phoneNumber = validated_phoneNumber
            )
        )

        if updated is None:
            raise ResourceNotFoundError(f'Customer {validated_id} not found')

        return updated
    
        # raise NotImplementedError("TODO: implement CustomerService.update_customer")
