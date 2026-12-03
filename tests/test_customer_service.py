"""Unit tests for CustomerService business logic."""

from __future__ import annotations

import pytest

from services.customer_service import CustomerService

# TODO: Write at least 2 unit tests (1 success + 1 failure) for each state-changing method:
# - create_customer (success: valid details; failure: invalid email/phone/name)
# - update_customer (success: update existing; failure: not found / invalid details)
# Also test get_customer and list_customers filtering by name or email.


@pytest.mark.skip(reason="TODO: implement after completing services/customer_service.py")
def test_create_customer_success(customer_service: CustomerService) -> None:
    """Verify creating a customer succeeds."""
    _ = customer_service


@pytest.mark.skip(reason="TODO: implement after completing services/customer_service.py")
def test_create_customer_failure(customer_service: CustomerService) -> None:
    """Verify creating a customer with invalid fields fails."""
    _ = customer_service
