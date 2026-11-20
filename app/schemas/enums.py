from enum import Enum


class OrderStatus(str, Enum):
    created = "created"
    assigned = "assigned"
    cancelled = "cancelled"
    completed = "completed"

class CourierStatus(str, Enum):
    busy = "busy"
    available = "available"
    offline = "offline"