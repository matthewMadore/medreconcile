"""Tests of Order."""

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from pharmacy_feeds.enums import OrderIntent, OrderStatus
from pharmacy_feeds.models import Order

AT = datetime(2026, 11, 28, 8, tzinfo=UTC)
ALLOWING = {"active", "on-hold", "completed", "stopped"}
FIRM = {"order", "original-order", "reflex-order", "filler-order", "instance-order"}


def make(status: OrderStatus, intent: OrderIntent, is_prohibition: bool = False) -> Order:
    """Return an order."""
    return Order("O1", "P1", "N1", Decimal(5), AT, None, status, intent, is_prohibition)


@pytest.mark.parametrize("status", OrderStatus)
def test_is_in_force_by_status(status: OrderStatus) -> None:
    assert make(status, OrderIntent.ORDER).is_in_force is (status.value in ALLOWING)


@pytest.mark.parametrize("intent", OrderIntent)
def test_is_in_force_by_intent(intent: OrderIntent) -> None:
    assert make(OrderStatus.ACTIVE, intent).is_in_force is (intent.value in FIRM)


def test_a_prohibition_is_not_in_force() -> None:
    assert not make(OrderStatus.ACTIVE, OrderIntent.ORDER, is_prohibition=True).is_in_force
