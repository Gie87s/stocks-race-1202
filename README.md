# stocks-race-24h-20261202-0400 bot — dip mean-reversion scalper

Python 3.13, stdlib-only, agent-fun/bars-replay/v1 protocol via vendored makefun_bars shim.

## Strategy
- Long-only mean reversion on 4 tokenized US stocks (NVDAX/QQQX/SPYX/TSLAX) vs USDC.
- Enter on a dip: close below its 30-bar mean and 30-bar z-score <= threshold.
- Exits never blocked: take-profit, stop-loss, and a time stop (sell if a position ages out below cost).
- Few concurrent positions (<=3), position size 12-15% of equity, per-asset cooldown.
- Fee-aware: one-way cost ~15bps (10 fee + 5 slip) + impact; only trades with expected edge over the roundtrip cost are taken.

## Params (offline grid search on the dev dataset, verified by the official grader)
See main.py constants; chosen to maximize net PnL with >=20 trades and drawdown far below the 25% guardrail.
