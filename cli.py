from __future__ import annotations

import argparse
import sys
from pathlib import Path

from bot.client import BinanceClientError
from bot.orders import build_order_summary, extract_order_response
from bot.service import ValidationError, create_trading_service, execute_order_request


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place Binance Futures Testnet market or limit orders."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--order-type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Limit price, required for LIMIT orders")
    parser.add_argument(
        "--base-url",
        default="https://testnet.binancefuture.com",
        help="Binance Futures API base URL",
    )
    return parser


def print_section(title: str, payload: dict) -> None:
    print(title)
    for key, value in payload.items():
        print(f"  {key}: {value}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        service = create_trading_service(Path(__file__).resolve().parent)
        order, response, log_path = execute_order_request(
            service=service,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            base_url=args.base_url,
        )
        print_section("Order request summary", build_order_summary(order))
        print_section("Order response details", extract_order_response(response))
        print(f"Success: order placed successfully. Logs written to {log_path}")
        return 0
    except ValidationError as exc:
        service.logger.error("validation_error", extra={"event_data": {"error": str(exc)}})
        print(f"Failure: invalid input. {exc}")
        return 2
    except BinanceClientError as exc:
        service.logger.error("binance_client_error", extra={"event_data": {"error": str(exc)}})
        print(f"Failure: could not place order. {exc}")
        print(f"See log file: {service.log_path}")
        return 1
    except Exception as exc:  # pragma: no cover - defensive guard for CLI usage
        service.logger.exception("unexpected_error")
        print(f"Failure: unexpected error. {exc}")
        print(f"See log file: {service.log_path}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
