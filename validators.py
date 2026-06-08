from decimal import Decimal, InvalidOperation
from typing import Optional


VALID_SIDES = frozenset({"BUY", "SELL"})
VALID_ORDER_TYPES = frozenset({"MARKET", "LIMIT", "STOP_MARKET"})


class ValidationError(ValueError):
    pass


def validate_symbol(value: str) -> str:
    s = value.strip().upper()
    if not s.isalnum() or len(s) < 3:
        raise ValidationError(f"Bad symbol '{value}' — expected something like BTCUSDT")
    return s


def validate_side(value: str) -> str:
    s = value.strip().upper()
    if s not in VALID_SIDES:
        raise ValidationError(f"side must be BUY or SELL, got '{value}'")
    return s


def validate_order_type(value: str) -> str:
    t = value.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValidationError(f"order type must be one of {sorted(VALID_ORDER_TYPES)}, got '{value}'")
    return t


def validate_quantity(value: str) -> str:
    try:
        q = Decimal(str(value))
    except InvalidOperation:
        raise ValidationError(f"quantity must be a number, got '{value}'")
    if q <= 0:
        raise ValidationError("quantity must be > 0")
    return str(q)


def validate_price(value: Optional[str], order_type: str) -> Optional[str]:
    if order_type not in {"LIMIT", "STOP_MARKET"}:
        return None
    if value is None:
        raise ValidationError(f"price is required for {order_type} orders")
    try:
        p = Decimal(str(value))
    except InvalidOperation:
        raise ValidationError(f"price must be a number, got '{value}'")
    if p <= 0:
        raise ValidationError("price must be > 0")
    return str(p)


def parse_and_validate(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
) -> dict:
    ot = order_type.strip().upper()
    return {
        "symbol":     validate_symbol(symbol),
        "side":       validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity":   validate_quantity(quantity),
        "price":      validate_price(price, ot),
    }
