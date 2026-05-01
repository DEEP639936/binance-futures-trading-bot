from __future__ import annotations

from decimal import Decimal, InvalidOperation

from bot.exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
VALID_TIME_IN_FORCE = {"GTC", "IOC", "FOK", "GTX"}


def normalize_symbol(symbol: str) -> str:
    symbol = (symbol or "").strip().upper()
    if not symbol:
        raise ValidationError("Symbol is required, example: BTCUSDT")
    if not symbol.endswith("USDT"):
        raise ValidationError("Only USDT-M futures symbols are supported, example: BTCUSDT")
    if not symbol.replace("USDT", "").isalnum():
        raise ValidationError("Symbol must contain only letters/numbers, example: BTCUSDT")
    return symbol


def validate_side(side: str) -> str:
    side = (side or "").strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError("Side must be BUY or SELL")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = (order_type or "").strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError("Order type must be MARKET or LIMIT")
    return order_type


def validate_positive_decimal(value: str | float | int, field_name: str) -> str:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid number") from None

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0")

    return format(decimal_value.normalize(), "f")


def validate_time_in_force(value: str) -> str:
    value = (value or "GTC").strip().upper()
    if value not in VALID_TIME_IN_FORCE:
        raise ValidationError("timeInForce must be one of: GTC, IOC, FOK, GTX")
    return value


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
    time_in_force: str = "GTC",
) -> dict[str, str]:
    validated = {
        "symbol": normalize_symbol(symbol),
        "side": validate_side(side),
        "type": validate_order_type(order_type),
        "quantity": validate_positive_decimal(quantity, "Quantity"),
    }

    if validated["type"] == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders")
        validated["price"] = validate_positive_decimal(price, "Price")
        validated["timeInForce"] = validate_time_in_force(time_in_force)
    elif price is not None:
        raise ValidationError("Price should not be provided for MARKET orders")

    return validated
