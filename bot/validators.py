"""Validation for CLI input before it ever hits the API."""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_TYPES = {"MARKET", "LIMIT", "STOP"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,15}$")


class ValidationError(Exception):
    pass


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"'{symbol}' doesn't look like a valid futures symbol (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"side must be one of {VALID_SIDES}, got '{side}'.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_TYPES:
        raise ValidationError(f"order type must be one of {VALID_TYPES}, got '{order_type}'.")
    return order_type


def validate_quantity(quantity) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValidationError("quantity must be greater than 0.")
    return quantity


def validate_price(price, order_type: str):
    if order_type in ("LIMIT", "STOP"):
        if price is None:
            raise ValidationError(f"price is required for {order_type} orders.")
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"price must be a number, got '{price}'.")
        if price <= 0:
            raise ValidationError("price must be greater than 0.")
        return price

    # MARKET orders ignore price entirely, even if the user passed one
    return None


def validate_stop_price(stop_price, order_type: str):
    if order_type == "STOP":
        if stop_price is None:
            raise ValidationError("stop_price is required for STOP orders.")
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValidationError(f"stop_price must be a number, got '{stop_price}'.")
        if stop_price <= 0:
            raise ValidationError("stop_price must be greater than 0.")
        return stop_price

    return None
