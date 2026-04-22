from __future__ import annotations

from decimal import Decimal
from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import OrderInput


def build_order_summary(order: OrderInput) -> dict[str, str]:
    summary = {
        "symbol": order.symbol,
        "side": order.side,
        "order_type": order.order_type,
        "quantity": format(order.quantity.normalize(), "f"),
    }

    if order.price is not None:
        summary["price"] = format(order.price.normalize(), "f")

    return summary


def submit_order(client: BinanceFuturesClient, order: OrderInput) -> dict[str, Any]:
    return client.place_order(
        symbol=order.symbol,
        side=order.side,
        order_type=order.order_type,
        quantity=order.quantity,
        price=order.price,
    )


def extract_order_response(response: dict[str, Any]) -> dict[str, Any]:
    return {
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice") or response.get("price"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
    }
