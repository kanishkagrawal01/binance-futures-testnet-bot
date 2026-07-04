# Trading Bot - Binance Futures Testnet

Small CLI tool for placing Market, Limit, and Stop-Limit orders on Binance's
USDT-M Futures Testnet. Built as a take-home task, kept intentionally simple:
one client module talks to the API, one orders module handles the business
logic, and a CLI wires it all together.

## Project structure

```
trading_bot/
  bot/
    client.py           # raw REST calls to Binance (signing, requests, error handling)
    orders.py            # OrderRequest + place_order() - the actual business logic
    validators.py         # CLI input validation
    logging_config.py     # shared logger, writes to logs/trading_bot.log
  cli.py                 # argparse entry point
  requirements.txt
  logs/                  # created at runtime, holds trading_bot.log
```

## Setup

1. Create a Binance Futures Testnet account: https://testnet.binancefuture.com
   (log in with GitHub, no separate signup needed).
2. Generate an API key + secret from the testnet dashboard.
3. Clone this repo and install dependencies:

   ```bash
   python3 -m venv venv
   source venv/bin/activate      # venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

4. Set your credentials as environment variables (never hardcode them):

   ```bash
   export BINANCE_TESTNET_API_KEY="your_key_here"
   export BINANCE_TESTNET_API_SECRET="your_secret_here"
   ```

## Usage

Market order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

Limit order:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

Stop-Limit order (bonus order type):

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP --quantity 0.01 --price 60000 --stop-price 60500
```

Every run prints:
- the order request summary (side/qty/symbol/type/price)
- SUCCESS with orderId / status / executedQty / avgPrice, or
- FAILED with the reason (validation error, Binance rejection, or network issue)

All requests, responses, and errors also get written to `logs/trading_bot.log`
with timestamps - that's the audit trail, the console output is just for
convenience.

## Assumptions

- Only USDT-M perpetual futures pairs are supported (this is what the testnet
  base URL points at).
- LIMIT orders default to `GTC` (good-till-cancelled) time in force since the
  task didn't ask for others.
- Quantity/price precision (lot size, tick size) isn't validated against
  exchange filters - Binance will reject the order itself if it violates a
  filter, and that rejection gets surfaced and logged as-is.
- Credentials are read from environment variables rather than a config file
  or CLI flag, so they don't end up in shell history or committed by accident.

## Error handling

- Bad CLI input (invalid symbol format, side, order type, missing price on a
  LIMIT/STOP order, non-numeric quantity) is caught before any network call
  is made, via `bot/validators.py`.
- Binance API errors (bad symbol, insufficient margin, etc.) raise
  `BinanceAPIError` and are logged with the full response payload.
- Network/timeout issues raise `BinanceNetworkError` separately, so it's easy
  to tell "Binance rejected this" apart from "couldn't reach Binance".

## Known limitations / possible next steps

- No OCO or TWAP support yet (Stop-Limit was the bonus type implemented here).
- No automated tests included - given more time I'd add unit tests around
  `validators.py` and mock the client in `orders.py` tests.
