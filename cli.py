#!/usr/bin/env python3
import argparse
import sys

from .orders import place_order


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
    )
    parser.add_argument("--symbol",     "-s", required=True)
    parser.add_argument("--side",             required=True, choices=["BUY", "SELL"], type=str.upper)
    parser.add_argument("--type",       "-t", dest="order_type", required=True,
                        choices=["MARKET", "LIMIT", "STOP_MARKET"], type=str.upper)
    parser.add_argument("--quantity",   "-q", required=True)
    parser.add_argument("--price",      "-p", default=None)
    parser.add_argument("--stop-price",       default=None)
    parser.add_argument("--api-key",          default=None)
    parser.add_argument("--api-secret",       default=None)

    args = parser.parse_args()

    if args.order_type == "LIMIT" and not args.price:
        parser.error("--price required for LIMIT orders")
    if args.order_type == "STOP_MARKET" and not args.stop_price:
        parser.error("--stop-price required for STOP_MARKET orders")

    place_order(
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
        api_key=args.api_key,
        api_secret=args.api_secret,
    )


if __name__ == "__main__":
    main()
