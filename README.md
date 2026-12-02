# Trading Bot

This bot implements a two-sleeve strategy for the make.fun stocks-race competition:

1.  **CORE SLEEVE (Passive PnL):** On the first batch after warmup, the bot invests 245 USDC into each of the four assets (NVDAX, QQQX, SPYX, TSLAX). These positions are held until the end of the trading window to capture long-term drift.

2.  **MICRO SLEEVE (Active Trading):** To satisfy the competition's requirement of at least 20 trades, this sleeve actively trades small 2 USDC lots.
    - Every 30 batches, the bot sells matured micro lots (those held for 4 or more batches).
    - It then buys a fresh 2 USDC lot of the asset with the lowest 30-bar Z-score (indicating a dip).
    - This allows the bot to maintain trading activity at a negligible cost, as these micro trades are tiny compared to the core portfolio.

This strategy minimizes trading fees and slippage by focusing on holding core assets while fulfilling the trading volume guardrail with inexpensive micro-positions.

[![make.fun · stocks-race-24h-20261202-0400](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/Gie87s/stocks-race-1202/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400/leaderboard)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/Gie87s/stocks-race-1202/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400)
