from typing import Optional

from .client import BinanceClient, BinanceAPIError
from .logging_config import setup_logger
from .validators import parse_and_validate, ValidationError

logger = setup_logger("trading_bot.orders")

_W = 46  # column width for output table


def _row(label: str, value: str) -> str:
    return f"  {label:<12} {value}"


def _divider() -> str:
    return "  " + "-" * _W


def print_request(params: dict) -> None:
    print(_divider())
    print(f"  {'ORDER':^{_W}}")
    print(_divider())
    print(_row("symbol",   params["symbol"]))
    print(_row("side",     params["side"]))
    print(_row("type",     params["order_type"]))
    print(_row("qty",      params["quantity"]))
    if params.get("price"):
        print(_row("price",  params["price"]))
    print(_divider())


def print_response(resp: dict) -> None:
    avg = resp.get("avgPrice") or resp.get("price") or "—"
    print(_row("order_id",  str(resp.get("orderId", "—"))))
    print(_row("status",    resp.get("status", "—")))
    print(_row("exec_qty",  resp.get("executedQty", "0")))
    print(_row("avg_price", avg))
    print(_divider())


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
    api_key: Optional[str] = None,
    api_secret: Optional[str] = None,
) -> dict:
    try:
        params = parse_and_validate(symbol, side, order_type, quantity, price)
    except ValidationError as exc:
        logger.error("validation: %s", exc)
        raise SystemExit(f"  error: {exc}")

    print_request(params)
    logger.info(
        "placing order symbol=%s side=%s type=%s qty=%s price=%s",
        params["symbol"], params["side"], params["order_type"],
        params["quantity"], params.get("price", "-"),
    )

    try:
        client = BinanceClient(api_key, api_secret)
        resp = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params.get("price"),
            stop_price=stop_price,
        )
    except EnvironmentError as exc:
        logger.error("config: %s", exc)
        raise SystemExit(f"  error: {exc}")
    except BinanceAPIError as exc:
        logger.error("api error: %s", exc)
        raise SystemExit(f"  api error: {exc}")
    except (ConnectionError, TimeoutError) as exc:
        logger.error("network: %s", exc)
        raise SystemExit(f"  network error: {exc}")

    logger.info(
        "order accepted orderId=%s status=%s execQty=%s",
        resp.get("orderId"), resp.get("status"), resp.get("executedQty"),
    )
    print_response(resp)
    print(f"  ok\n")
    return resp
