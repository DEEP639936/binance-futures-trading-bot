from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests

from bot.exceptions import BinanceAPIError

DEFAULT_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    """Small REST client for Binance USDT-M Futures Testnet."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = DEFAULT_BASE_URL,
        recv_window: int = 5000,
        timeout: int = 15,
        logger: logging.Logger | None = None,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET are required")

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.recv_window = recv_window
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})
        self.logger = logger or logging.getLogger("trading_bot")

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        return hmac.new(self.api_secret, query_string.encode("utf-8"), hashlib.sha256).hexdigest()

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        params = dict(params or {})

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = self.recv_window
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        safe_params = {k: v for k, v in params.items() if k != "signature"}
        self.logger.info("API request | method=%s endpoint=%s params=%s", method, endpoint, safe_params)

        try:
            response = self.session.request(method, url, params=params, timeout=self.timeout)
        except requests.Timeout as exc:
            self.logger.exception("Network timeout while calling Binance")
            raise BinanceAPIError("Network timeout while calling Binance API") from exc
        except requests.RequestException as exc:
            self.logger.exception("Network failure while calling Binance")
            raise BinanceAPIError(f"Network failure: {exc}") from exc

        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}

        self.logger.info("API response | status_code=%s body=%s", response.status_code, payload)

        if not response.ok:
            message = payload.get("msg") if isinstance(payload, dict) else response.text
            code = payload.get("code") if isinstance(payload, dict) else response.status_code
            raise BinanceAPIError(f"Binance API error [{code}]: {message}")

        return payload

    def ping(self) -> dict[str, Any]:
        return self._request("GET", "/fapi/v1/ping")

    def place_order(self, order_params: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", params=order_params, signed=True)
