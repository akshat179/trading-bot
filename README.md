# trading_bot

CLI for placing orders on Binance Futures Testnet (USDT-M).

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export BINANCE_API_KEY=<your_key>
export BINANCE_API_SECRET=<your_secret>
```

Get credentials at [testnet.binancefuture.com](https://testnet.binancefuture.com) → login with GitHub → API Key.

## Usage

```bash
# market order
python -m bot.cli -s BTCUSDT --side BUY -t MARKET -q 0.001

# limit order
python -m bot.cli -s ETHUSDT --side SELL -t LIMIT -q 0.01 -p 3200

# stop-market order
python -m bot.cli -s BTCUSDT --side BUY -t STOP_MARKET -q 0.001 --stop-price 70000
```

Logs are written to `trading_bot.log` (DEBUG) and stdout (INFO).

## Structure

```
bot/
  client.py         — Binance REST wrapper, HMAC signing
  orders.py         — order flow, output formatting
  validators.py     — input parsing and validation
  logging_config.py — rotating file + console handlers
  cli.py            — argparse entry point
```

## Notes

- `timeInForce` defaults to GTC for limit orders
- Credentials can also be passed via `--api-key` / `--api-secret` flags
- Only USDT-M linear perpetuals are supported
