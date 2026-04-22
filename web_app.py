from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from bot.client import BinanceClientError
from bot.service import (
    ValidationError,
    create_trading_service,
    execute_order_request,
    serialize_order_result,
)


PROJECT_ROOT = Path(__file__).resolve().parent
WEB_DIR = PROJECT_ROOT / "web"
service = create_trading_service(PROJECT_ROOT)

app = FastAPI(title="Binance Futures Testnet Trading Bot")
app.mount("/assets", StaticFiles(directory=WEB_DIR), name="assets")


class OrderPayload(BaseModel):
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None
    base_url: str | None = "https://testnet.binancefuture.com"


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.post("/api/orders")
async def create_order(payload: OrderPayload) -> dict:
    try:
        order, response, log_path = execute_order_request(
            service=service,
            symbol=payload.symbol,
            side=payload.side,
            order_type=payload.order_type,
            quantity=payload.quantity,
            price=payload.price,
            base_url=payload.base_url,
        )
        return serialize_order_result(order, response, log_path)
    except ValidationError as exc:
        service.logger.error("validation_error", extra={"event_data": {"error": str(exc)}})
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except BinanceClientError as exc:
        service.logger.error("binance_client_error", extra={"event_data": {"error": str(exc)}})
        raise HTTPException(
            status_code=502,
            detail=f"Could not place order. {exc}",
        ) from exc
    except Exception as exc:  # pragma: no cover - defensive guard for web usage
        service.logger.exception("unexpected_error")
        raise HTTPException(status_code=500, detail="Unexpected server error.") from exc
