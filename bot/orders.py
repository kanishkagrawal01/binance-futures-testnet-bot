"""Order building/placement logic, separate from the raw API client."""

from bot.client import FuturesTestnetClient, BinanceAPIError, BinanceNetworkError
from bot.logging_config import get_logger
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    ValidationError,
)

logger = get_logger("bot.orders")


class OrderRequest:
    def __init__(self, symbol, side, order_type, quantity, price=None, stop_price=None):
        self.symbol = validate_symbol(symbol)
        self.side = validate_side(side)
        self.order_type = validate_order_type(order_type)
        self.quantity = validate_quantity(quantity)
        self.price = validate_price(price, self.order_type)
        self.stop_price = validate_stop_price(stop_price, self.order_type)

    def summary(self) -> str:
        base = f"{self.side} {self.quantity} {self.symbol} ({self.order_type})"
        if self.order_type == "LIMIT":
            base += f" @ {self.price}"
        elif self.order_type == "STOP":
            base += f" @ {self.price} (trigger {self.stop_price})"
        return base


def place_order(client: FuturesTestnetClient, order: OrderRequest) -> dict:
    """Sends the order and returns the parsed response, or raises."""
    logger.info("Placing order: %s", order.summary())

    try:
        response = client.place_order(
            symbol=order.symbol,
            side=order.side,
            order_type=order.order_type,
            quantity=order.quantity,
            price=order.price,
            stop_price=order.stop_price,
        )
    except BinanceAPIError as exc:
        logger.error("Order rejected by Binance: %s", exc)
        raise
    except BinanceNetworkError as exc:
        logger.error("Order failed due to network issue: %s", exc)
        raise

    logger.info(
        "Order accepted: orderId=%s status=%s executedQty=%s avgPrice=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
        response.get("avgPrice"),
    )
    return response
