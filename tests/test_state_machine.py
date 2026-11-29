import pytest

from app.core.exceptions import InvalidTransitionError
from app.schemas.enums import OrderStatus
from app.services.state_machine import ensure_transition


def test_allowed_transitions() -> None:
    ensure_transition(OrderStatus.created, OrderStatus.searching_courier)
    ensure_transition(OrderStatus.searching_courier, OrderStatus.assigned)
    ensure_transition(OrderStatus.assigned, OrderStatus.accepted)
    ensure_transition(OrderStatus.accepted, OrderStatus.completed)
    ensure_transition(OrderStatus.assigned, OrderStatus.cancelled)


def test_forbidden_transitions() -> None:
    with pytest.raises(InvalidTransitionError):
        ensure_transition(OrderStatus.completed, OrderStatus.assigned)

    with pytest.raises(InvalidTransitionError):
        ensure_transition(OrderStatus.cancelled, OrderStatus.accepted)
