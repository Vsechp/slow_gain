#!/usr/bin/env bash
# Freqtrade DEMO setup for Bybit futures (dry-run, fake money, no API keys).
# Usage: bash setup.sh        Needs Docker Desktop running.
set -e
command -v docker >/dev/null || { echo "Install and start Docker Desktop first"; exit 1; }
mkdir -p ft && cd ft
[ -f docker-compose.yml ] || curl -fsSL -o docker-compose.yml \
  https://raw.githubusercontent.com/freqtrade/freqtrade/stable/docker-compose.yml
docker compose run --rm freqtrade create-userdir --userdir user_data
cat > user_data/config.json <<'JSON'
{
  "max_open_trades": 3,
  "stake_currency": "USDT",
  "stake_amount": 100,
  "dry_run": true,
  "dry_run_wallet": 1000,
  "trading_mode": "futures",
  "margin_mode": "isolated",
  "timeframe": "1h",
  "cancel_open_orders_on_exit": false,
  "entry_pricing": {"price_side": "same", "use_order_book": true, "order_book_top": 1},
  "exit_pricing": {"price_side": "same", "use_order_book": true, "order_book_top": 1},
  "exchange": {
    "name": "bybit",
    "key": "", "secret": "",
    "pair_whitelist": ["BTC/USDT:USDT", "ETH/USDT:USDT"],
    "pair_blacklist": []
  },
  "pairlists": [{"method": "StaticPairList"}],
  "api_server": {"enabled": false},
  "bot_name": "demo",
  "initial_state": "running"
}
JSON
echo "=== Is NVDA available on Bybit? ==="
docker compose run --rm freqtrade list-markets --exchange bybit --trading-mode futures --print-list 2>&1 | tr ',' '\n' | grep -i nvda || echo "no NVDA market (or geo/network error above)"
docker compose run --rm freqtrade new-strategy --strategy DemoStrategy || true
echo "=== Download 180 days of data ==="
docker compose run --rm freqtrade download-data --config user_data/config.json --days 180 --timeframes 1h
echo "=== Backtest ==="
docker compose run --rm freqtrade backtesting --config user_data/config.json --strategy DemoStrategy --timerange 20260601-
echo "Done. To start demo trading:  cd ft && docker compose run -d freqtrade trade --config user_data/config.json --strategy DemoStrategy"
