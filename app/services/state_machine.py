from app.core.exceptions import InvalidTransitionError
from app.schemas.enums import OrderStatus

ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.created: {OrderStatus.searching_courier, OrderStatus.cancelled},
    OrderStatus.searching_courier: {OrderStatus.assigned, OrderStatus.cancelled},
    OrderStatus.assigned: {OrderStatus.accepted, OrderStatus.cancelled},
    OrderStatus.accepted: {OrderStatus.completed},
    OrderStatus.completed: set(),
    OrderStatus.cancelled: set(),
}


def ensure_transition(
    current: str | OrderStatus,
    target: str | OrderStatus,
) -> None:
    """Raise if a status change is not allowed."""
    current_status = OrderStatus(current)
    target_status = OrderStatus(target)

    if target_status not in ALLOWED_TRANSITIONS[current_status]:
        raise InvalidTransitionError(
            f"Cannot transition from {current_status.value} to {target_status.value}"
        )