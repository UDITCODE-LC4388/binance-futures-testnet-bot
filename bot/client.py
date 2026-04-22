from __future__ import annotations

import hashlib
import hmac
import logging
import time
from dataclasses import dataclass
from decimal import Decimal
from urllib.parse import urlencode

import requests


class BinanceClientError(RuntimeError):
    """Raised for Binance API and network errors."""


@dataclass(frozen=True)
class BinanceConfig:
    api_key: str
    api_secret: str
    base_url: str = "https://testnet.binancefuture.com"
    recv_window: int = 5000
    timeout: int = 10


class BinanceFuturesClient:
    def __init__(self, config: BinanceConfig, logger: logging.Logger) -> None:
        if not config.api_key or not config.api_secret:
            raise BinanceClientError("BINANCE_API_KEY and BINANCE_API_SECRET must be set.")

        self.config = config
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": config.api_key})

    def _sign(self, query_string: str) -> str:
        return hmac.new(
            self.config.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(self, method: str, path: str, payload: dict[str, str]) -> dict:
        params = {
            **payload,
            "recvWindow": str(self.config.recv_window),
            "timestamp": str(int(time.time() * 1000)),
        }
        query_string = urlencode(params)
        signature = self._sign(query_string)
        url = f"{self.config.base_url}{path}?{query_string}&signature={signature}"

        self.logger.info(
            "binance_request",
            extra={
                "event_data": {
                    "method": method,
                    "path": path,
                    "payload": payload,
                }
            },
        )

        try:
            response = self.session.request(method, url, timeout=self.config.timeout)
        except requests.RequestException as exc:
            self.logger.exception("binance_network_error")
            raise BinanceClientError(f"Network error while calling Binance: {exc}") from exc

        body: dict | str
        try:
            body = response.json()
        except ValueError:
            body = response.text

        self.logger.info(
            "binance_response",
            extra={
                "event_data": {
                    "status_code": response.status_code,
                    "body": body,
                }
            },
        )

        if response.status_code >= 400:
            if isinstance(body, dict):
                message = body.get("msg", "Unknown Binance error")
                code = body.get("code", "unknown")
                raise BinanceClientError(f"Binance API error {code}: {message}")
            raise BinanceClientError(f"Binance API error: {response.text}")

        if not isinstance(body, dict):
            raise BinanceClientError("Unexpected Binance response format.")

        return body

    def place_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: Decimal,
        price: Decimal | None = None,
    ) -> dict:
        payload = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": format(quantity.normalize(), "f"),
            "newOrderRespType": "RESULT",
        }

        if order_type == "LIMIT":
            payload["timeInForce"] = "GTC"
            payload["price"] = format(price.normalize(), "f") if price is not None else ""

        return self._request("POST", "/fapi/v1/order", payload)
