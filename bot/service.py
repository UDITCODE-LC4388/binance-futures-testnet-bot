from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from bot.client import BinanceConfig, BinanceFuturesClient
from bot.logging_config import configure_logging
from bot.orders import build_order_summary, extract_order_response, submit_order
from bot.validators import OrderInput, ValidationError, validate_order_input


@dataclass(frozen=True)
class TradingService:
    logger: logging.Logger
    log_path: Path
    project_root: Path
    default_base_url: str


def create_trading_service(project_root: Path) -> TradingService:
    load_dotenv(project_root / ".env")
    log_path = configure_logging(project_root / "logs")
    return TradingService(
        logger=logging.getLogger("trading_bot"),
        log_path=log_path,
        project_root=project_root,
        default_base_url="https://testnet.binancefuture.com",
    )


def _build_client(service: TradingService, base_url: str | None) -> BinanceFuturesClient:
    return BinanceFuturesClient(
        BinanceConfig(
            api_key=os.getenv("BINANCE_API_KEY", ""),
            api_secret=os.getenv("BINANCE_API_SECRET", ""),
            base_url=base_url or service.default_base_url,
        ),
        logger=service.logger,
    )


def execute_order_request(
    *,
    service: TradingService,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
    base_url: str | None = None,
) -> tuple[OrderInput, dict, Path]:
    order = validate_order_input(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )
    client = _build_client(service, base_url)
    response = submit_order(client, order)
    return order, response, service.log_path


def serialize_order_result(order: OrderInput, response: dict, log_path: Path) -> dict:
    return {
        "request": build_order_summary(order),
        "response": extract_order_response(response),
        "message": f"Success: order placed successfully. Logs written to {log_path}",
        "log_path": str(log_path),
    }


__all__ = [
    "TradingService",
    "ValidationError",
    "create_trading_service",
    "execute_order_request",
    "serialize_order_result",
]
