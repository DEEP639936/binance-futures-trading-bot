from __future__ import annotations

import argparse
import os
import sys
from typing import Any

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceFuturesClient, DEFAULT_BASE_URL
from bot.exceptions import BinanceAPIError, ValidationError
from bot.logging_config import LOG_FILE, setup_logging
from bot.orders import OrderService

console = Console()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place MARKET and LIMIT orders on Binance USDT-M Futures Testnet.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="BUY or SELL")
    parser.add_argument("--type", required=True, choices=["MARKET", "LIMIT", "market", "limit"], help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Required for LIMIT orders, e.g. 65000")
    parser.add_argument("--time-in-force", default="GTC", help="LIMIT order timeInForce: GTC, IOC, FOK, GTX")
    parser.add_argument("--base-url", default=None, help="Override Binance Futures Testnet base URL")
    parser.add_argument("--debug", action="store_true", help="Enable verbose console logs")
    return parser.parse_args()


def print_order_summary(order_request: dict[str, str]) -> None:
    table = Table(title="Order Request Summary", show_header=True, header_style="bold")
    table.add_column("Field")
    table.add_column("Value")
    for key in ["symbol", "side", "type", "quantity", "price", "timeInForce"]:
        if key in order_request:
            table.add_row(key, str(order_request[key]))
    console.print(table)


def print_order_response(response: dict[str, Any]) -> None:
    table = Table(title="Order Response Details", show_header=True, header_style="bold")
    table.add_column("Field")
    table.add_column("Value")

    fields = ["orderId", "symbol", "status", "executedQty", "avgPrice", "price", "type", "side", "updateTime"]
    for field in fields:
        value = response.get(field, "N/A")
        table.add_row(field, str(value))

    console.print(table)


def main() -> int:
    load_dotenv()
    args = parse_args()
    logger = setup_logging(debug=args.debug)

    api_key = os.getenv("BINANCE_API_KEY", "")
    api_secret = os.getenv("BINANCE_API_SECRET", "")
    base_url = args.base_url or os.getenv("BINANCE_BASE_URL", DEFAULT_BASE_URL)

    try:
        client = BinanceFuturesClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=base_url,
            logger=logger,
        )
        service = OrderService(client)

        order_request = service.build_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            time_in_force=args.time_in_force,
        )
        print_order_summary(order_request)
        logger.info("Validated order request: %s", order_request)

        response = client.place_order(order_request)
        print_order_response(response)
        console.print(Panel.fit("✅ Order placed successfully", style="bold green"))
        console.print(f"Log file: {LOG_FILE}")
        return 0

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        console.print(Panel.fit(f"❌ Validation failed: {exc}", style="bold red"))
        return 2
    except (ValueError, BinanceAPIError) as exc:
        logger.error("Order failed: %s", exc)
        console.print(Panel.fit(f"❌ Order failed: {exc}", style="bold red"))
        return 1
    except KeyboardInterrupt:
        logger.warning("User cancelled the operation")
        console.print("Cancelled by user.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
