"""Unit tests for CustomerService business logic."""

from __future__ import annotations

import pytest

from models.dto import CustomerCreateDTO, CustomerUpdateDTO
from services.customer_service import CustomerService
from services.exceptions import ResourceNotFoundError, ShopValidationError


def test_create_customer_success(customer_service: CustomerService) -> None:
    """Creating a valid customer should normalize fields and return CustomerDTO."""
    payload = CustomerCreateDTO(
        name="  Alice  ",
        email="  Alice@Test.COM ",
        phoneNumber=" +36 30 123 4567 ",
    )

    created = customer_service.create_customer(payload)

    assert created.id != ""
    assert created.name == "Alice"
    assert created.email == "alice@test.com"
    assert created.phoneNumber == "+36 30 123 4567"


def test_create_customer_failure(customer_service: CustomerService) -> None:
    """Invalid name, email, or phone number should raise ShopValidationError."""
    bad_name = CustomerCreateDTO(
        name="   ",
        email="alice@test.com",
        phoneNumber="+36 30 123 4567",
    )
    with pytest.raises(ShopValidationError):
        customer_service.create_customer(bad_name)

    bad_email = CustomerCreateDTO(
        name="Alice",
        email="invalid-email",
        phoneNumber="+36 30 123 4567",
    )
    with pytest.raises(ShopValidationError):
        customer_service.create_customer(bad_email)

    bad_phone = CustomerCreateDTO(
        name="Alice",
        email="alice@test.com",
        phoneNumber="123",
    )
    with pytest.raises(ShopValidationError):
        customer_service.create_customer(bad_phone)


def test_get_customer_success(customer_service: CustomerService) -> None:
    """Fetching an existing customer by id should return it."""
    payload = CustomerCreateDTO(
        name="Alice",
        email="alice@test.com",
        phoneNumber="+36 30 123 4567",
    )
    created = customer_service.create_customer(payload)

    fetched = customer_service.get_customer(created.id)

    assert fetched.id == created.id
    assert fetched.name == "Alice"
    assert fetched.email == "alice@test.com"


def test_get_customer_failure(customer_service: CustomerService) -> None:
    """Fetching a missing customer should raise ResourceNotFoundError."""
    with pytest.raises(ResourceNotFoundError):
        customer_service.get_customer("missing-id")


def test_list_customers_success(customer_service: CustomerService) -> None:
    """Listing customers should support filtering by name and email."""
    customer_service.create_customer(
        CustomerCreateDTO(
            name="Alice Smith",
            email="alice@shop.com",
            phoneNumber="+36 30 111 1111",
        )
    )
    customer_service.create_customer(
        CustomerCreateDTO(
            name="Bob Jones",
            email="bob@example.org",
            phoneNumber="+36 30 222 2222",
        )
    )

    listed_all = customer_service.list_customers()
    assert len(listed_all) == 2

    by_name = customer_service.list_customers(name="alice")
    assert len(by_name) == 1
    assert by_name[0].name == "Alice Smith"

    by_email = customer_service.list_customers(email="EXAMPLE.ORG")
    assert len(by_email) == 1
    assert by_email[0].name == "Bob Jones"


def test_update_customer_success(customer_service: CustomerService) -> None:
    """Updating an existing customer should persist new fields."""
    created = customer_service.create_customer(
        CustomerCreateDTO(
            name="Alice",
            email="alice@old.com",
            phoneNumber="+36 30 111 1111",
        )
    )

    payload = CustomerUpdateDTO(
        name="Alice New",
        email="Alice@New.COM",
        phoneNumber="+36 30 999 8888",
    )
    updated = customer_service.update_customer(created.id, payload)

    assert updated.id == created.id
    assert updated.name == "Alice New"
    assert updated.email == "alice@new.com"
    assert updated.phoneNumber == "+36 30 999 8888"


def test_update_customer_failure(customer_service: CustomerService) -> None:
    """Updating a missing customer or passing invalid email should fail."""
    payload = CustomerUpdateDTO(
        name="Nobody",
        email="nobody@test.com",
        phoneNumber="+36 30 123 4567",
    )
    with pytest.raises(ResourceNotFoundError):
        customer_service.update_customer("missing-id", payload)

    created = customer_service.create_customer(
        CustomerCreateDTO(
            name="Alice",
            email="alice@test.com",
            phoneNumber="+36 30 111 1111",
        )
    )
    bad_payload = CustomerUpdateDTO(
        name="Alice",
        email="not-an-email",
        phoneNumber="+36 30 111 1111",
    )
    with pytest.raises(ShopValidationError):
        customer_service.update_customer(created.id, bad_payload)
