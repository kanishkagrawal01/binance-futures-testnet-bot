"""CLI entry point for the trading bot.

Example:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
"""

import argparse
import os
import sys

from bot.client import FuturesTestnetClient, BinanceAPIError, BinanceNetworkError
from bot.orders import OrderRequest, place_order
from bot.validators import ValidationError
from bot.logging_config import get_logger

logger = get_logger("cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Place orders on Binance Futures Testnet (USDT-M).")
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", dest="order_type", required=True, help="MARKET, LIMIT, or STOP")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", required=False, help="Required for LIMIT and STOP orders")
    parser.add_argument("--stop-price", dest="stop_price", required=False, help="Required for STOP orders")
    return parser


def get_credentials():
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY")
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET")
    if not api_key or not api_secret:
        print(
            "Missing credentials. Set BINANCE_TESTNET_API_KEY and "
            "BINANCE_TESTNET_API_SECRET as environment variables."
        )
        sys.exit(1)
    return api_key, api_secret


def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        order = OrderRequest(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        print(f"Invalid input: {exc}")
        sys.exit(1)

    print(f"\nOrder request: {order.summary()}\n")

    api_key, api_secret = get_credentials()
    client = FuturesTestnetClient(api_key, api_secret)

    try:
        response = place_order(client, order)
    except BinanceAPIError as exc:
        print(f"FAILED - Binance rejected the order: {exc.payload}")
        sys.exit(1)
    except BinanceNetworkError as exc:
        print(f"FAILED - network error: {exc}")
        sys.exit(1)

    print("SUCCESS")
    print(f"  orderId:      {response.get('orderId')}")
    print(f"  status:       {response.get('status')}")
    print(f"  executedQty:  {response.get('executedQty')}")
    print(f"  avgPrice:     {response.get('avgPrice')}")


if __name__ == "__main__":
    main()
