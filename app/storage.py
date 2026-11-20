from dataclasses import dataclass
from typing import Dict

from app.schemas.courier import CourierStatus
from app.schemas.order import OrderStatus

@dataclass
class Courier:
    courier_id: int
    courier_name: str
    courier_status: CourierStatus = CourierStatus.available

@dataclass
class Order:
    order_id: int
    order_title: str
    order_status: OrderStatus = OrderStatus.created
    courier_id: int | None = None

couriers: Dict[int, Courier] = {}
orders: Dict[int, Order] = {}

_courier_seq = 0
_order_seq = 0

# For couriers
def create_courier(name: str, status: CourierStatus) -> Courier:
    global _courier_seq
    _courier_seq += 1
    courier = Courier(courier_id=_courier_seq, courier_name=name, courier_status=status)
    couriers[_courier_seq] = courier
    return courier

def get_courier_by_id(courier_id: int) -> Courier | None:
    return couriers.get(courier_id)

def list_couriers() -> list[Courier]:
    return list(couriers.values())

def find_available_courier() -> Courier | None:
    for courier in couriers.values():
        if courier.courier_status == CourierStatus.available:
            return courier
    return None

# For orders
def create_order(title: str) -> Order:
    global _order_seq
    _order_seq += 1
    order = Order(order_id=_order_seq, order_title=title)
    orders[_order_seq] = order
    return order

def get_order_by_id(order_id: int) -> Order | None:
    return orders.get(order_id)

def list_orders() -> list[Order]:
    return list(orders.values())

