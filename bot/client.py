"""Thin wrapper around the Binance USDT-M Futures Testnet REST API.

Kept dependency-free (just `requests`) so it's easy to read and audit -
no hidden magic from the python-binance SDK.
"""

import hashlib
import hmac
import time
from urllib.parse import urlencode

import requests

from bot.logging_config import get_logger

logger = get_logger("bot.client")

BASE_URL = "https://testnet.binancefuture.com"
ORDER_ENDPOINT = "/fapi/v1/order"
RECV_WINDOW = 5000


class BinanceAPIError(Exception):
    """Raised when Binance returns a non-2xx response."""

    def __init__(self, status_code, payload):
        self.status_code = status_code
        self.payload = payload
        super().__init__(f"Binance API error [{status_code}]: {payload}")


class BinanceNetworkError(Exception):
    """Raised on connection/timeout issues talking to Binance."""


class FuturesTestnetClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL, timeout: int = 10):
        if not api_key or not api_secret:
            raise ValueError("API key and secret are required.")
        self.api_key = api_key
        self.api_secret = api_secret.encode()
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = RECV_WINDOW
        query = urlencode(params)
        signature = hmac.new(self.api_secret, query.encode(), hashlib.sha256).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, path: str, params: dict) -> dict:
        url = self.base_url + path
        signed_params = self._sign(params)

        logger.debug("Request %s %s | params=%s", method, path, {
            k: v for k, v in signed_params.items() if k != "signature"
        })

        try:
            response = self.session.request(method, url, params=signed_params, timeout=self.timeout)
        except requests.exceptions.RequestException as exc:
            logger.error("Network error calling %s: %s", path, exc)
            raise BinanceNetworkError(str(exc)) from exc

        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}

        if response.status_code != 200:
            logger.error("Binance returned %s for %s: %s", response.status_code, path, payload)
            raise BinanceAPIError(response.status_code, payload)

        logger.info("Response %s %s | %s", method, path, payload)
        return payload

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float,
                     price: float = None, stop_price: float = None) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"
        elif order_type == "STOP":
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = "GTC"

        return self._request("POST", ORDER_ENDPOINT, params)
