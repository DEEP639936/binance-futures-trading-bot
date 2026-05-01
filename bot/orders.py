from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import validate_order_inputs


class OrderService:
    """Application service for validating and placing futures orders."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def build_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        time_in_force: str = "GTC",
    ) -> dict[str, str]:
        return validate_order_inputs(symbol, side, order_type, quantity, price, time_in_force)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        time_in_force: str = "GTC",
    ) -> tuple[dict[str, str], dict[str, Any]]:
        request = self.build_order(symbol, side, order_type, quantity, price, time_in_force)
        response = self.client.place_order(request)
        return request, response
