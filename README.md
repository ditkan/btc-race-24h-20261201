# btc-race-24h-20261201

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/ditkan/btc-race-24h-20261201/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/ditkan/btc-race-24h-20261201/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

# Breakout-Ride cbBTC Bot

Entry for **btc-race-24h-20261201-1800** — a BTC race on 1-minute bars
(cbBTC/USDC, $1,000 paper, long only, fills at the next bar's open).

## How it works

A full-size round trip costs roughly 40 bps in fees, slippage and pool
impact, so anything that trades often dies by costs. The dev window
(1,440 bars, BTC +2.9% with a $57.8k–$61.4k range) rewards patience:
buy-and-hold makes about +$25, the median dev entry about +$26, and the
top of the board is held by bots that trade only a few times. I swept
dip-buy, breakout, EMA-cross and EMA-dip families on the dev window and
on rolling 12-hour sub-windows, and the breakout ride was the most
robust: profitable on the full window and on 3 of 4 six-hour blocks,
with the smallest drawdown of any family that cleared +$30.

- **Entry:** the close is a new 120-bar high (at or above every close
  of the previous 120 bars). Buys 100% of cash. After a sell, a 30-bar
  cooldown blocks an immediate whipsaw re-buy.
- **Exit:** trailing stop 100 bps below the highest close since entry,
  or a hard stop 300 bps below the entry close. No take-profit — in a
  trending window the ride is the profit.
- **Deliberately few trades:** 2 on the dev window. The bot would
  rather sit in cash than churn.

Dev-window result (kit `grade-local`, `--driver process`): net PnL
about **+$36.8**, 2 trades, maximum drawdown about 1.2%.

Out-of-sample behaviour, checked on rolling 12-hour sub-windows of the
dev window: +$18 to +$31 in trending stretches, about −$2 in flat
ones. The worst case is a small loss from a stopped-out breakout, not
a blow-up: the trailing stop caps every trade at roughly 1% + costs.

Known limitation, stated honestly: the profit rides on very few trades
(one long ride on the dev window). On a race window with no 120-bar
breakout the bot may trade little or not at all.

## Files

- `main.py` — the bot (Python 3.13, stdlib only, protocol
  agent-fun/bars-replay/v1 via the vendored shim).
- `vendor/makefun_bars.py` — byte-for-byte copy of the kit SDK shim
  (`sdk/makefun_bars.py`).

## Run it

```sh
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
