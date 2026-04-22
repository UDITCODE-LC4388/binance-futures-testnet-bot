from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


class ValidationError(ValueError):
    """Raised when CLI input is invalid."""


@dataclass(frozen=True)
class OrderInput:
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None


def _parse_decimal(field_name: str, raw_value: str | None) -> Decimal:
    if raw_value is None:
        raise ValidationError(f"{field_name} is required.")

    try:
        value = Decimal(raw_value)
    except InvalidOperation as exc:
        raise ValidationError(f"{field_name} must be a valid number.") from exc

    if value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return value


def validate_order_input(
    *,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> OrderInput:
    normalized_symbol = symbol.strip().upper()
    normalized_side = side.strip().upper()
    normalized_type = order_type.strip().upper()

    if not normalized_symbol:
        raise ValidationError("symbol is required.")

    if normalized_side not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL.")

    if normalized_type not in VALID_ORDER_TYPES:
        raise ValidationError("order type must be MARKET or LIMIT.")

    parsed_quantity = _parse_decimal("quantity", quantity)

    parsed_price = None
    if normalized_type == "LIMIT":
        parsed_price = _parse_decimal("price", price)
    elif price is not None:
        raise ValidationError("price should only be provided for LIMIT orders.")

    return OrderInput(
        symbol=normalized_symbol,
        side=normalized_side,
        order_type=normalized_type,
        quantity=parsed_quantity,
        price=parsed_price,
    )
