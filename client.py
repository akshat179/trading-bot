import hashlib
import hmac
import os
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"

logger = setup_logger("trading_bot.client")


class BinanceAPIError(Exception):
    def __init__(self, code: int, msg: str):
        self.code = code
        self.msg = msg
        super().__init__(f"[{code}] {msg}")


class BinanceClient:
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        self.api_key = api_key or os.environ.get("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.environ.get("BINANCE_API_SECRET", "")

        if not self.api_key or not self.api_secret:
            raise EnvironmentError(
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set."
            )

        self._session = requests.Session()
        self._session.headers["X-MBX-APIKEY"] = self.api_key

    def _sign(self, params: dict) -> dict:
        payload = urlencode(params)
        sig = hmac.new(
            self.api_secret.encode(),
            payload.encode(),
            hashlib.sha256,
        ).hexdigest()
        return {**params, "signature": sig}

    def _request(self, method: str, path: str, params: Optional[dict] = None) -> Any:
        params = {**(params or {}), "timestamp": int(time.time() * 1000)}
        params = self._sign(params)

        safe_params = {k: v for k, v in params.items() if k != "signature"}
        logger.debug("%s %s params=%s", method, path, safe_params)

        try:
            resp = self._session.request(method, BASE_URL + path, params=params, timeout=10)
        except requests.ConnectionError as exc:
            raise ConnectionError(f"Unreachable: {BASE_URL}") from exc
        except requests.Timeout:
            raise TimeoutError(f"Request timed out ({path})")

        logger.debug("HTTP %d  %s", resp.status_code, resp.text[:400])

        data = resp.json()
        if isinstance(data, dict) and data.get("code", 0) < 0:
            raise BinanceAPIError(data["code"], data.get("msg", "unknown"))

        return data

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
        time_in_force: str = "GTC",
    ) -> Dict:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force
        elif order_type == "STOP_MARKET" and stop_price:
            params["stopPrice"] = stop_price

        return self._request("POST", "/fapi/v1/order", params)
