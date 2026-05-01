class TradingBotError(Exception):
    """Base exception for application-level trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when CLI input validation fails."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns a non-success API response."""
