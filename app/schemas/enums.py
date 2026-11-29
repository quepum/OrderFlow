from enum import Enum


class OrderStatus(str, Enum):
    """Order lifecycle states."""
    created = "created"
    searching_courier = "searching_courier"
    assigned = "assigned"
    cancelled = "cancelled"
    completed = "completed"
    accepted = "accepted"

class CourierStatus(str, Enum):
    """Courier availability states."""
    busy = "busy"
    available = "available"
    offline = "offline"

class OrderEventType(str, Enum):
    """Types of order audit events."""
    order_created = "order_created"
    search_started = "search_started"
    courier_assigned = "courier_assigned"
    order_accepted = "order_accepted"
    order_completed = "order_completed"
    order_cancelled = "order_cancelled"

class UserRole(str, Enum):
    """Application roles."""
    admin = "admin"
    manager = "manager"
    courier = "courier"