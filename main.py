"""Breakout-ride bot for make.fun "Race a BTC trading bot live for 24 hours".

Strategy (one asset, CBBTC/USDC, 1-minute bars, long only, $1,000 paper):
patient trend riding, very few trades. A full round trip costs roughly
40 bps in fees, slippage and pool impact, so frequent trading is a
loser here; this bot waits for a genuine breakout and then rides it.

- Entry: the bar's close is a new 120-bar high (at or above every close
  of the previous 120 bars). Buy with all cash. After a sell, wait
  30 bars before any new entry so a whipsaw does not buy straight back.
- Exit: a trailing stop 100 bps below the highest close seen since
  entry, or a hard stop 300 bps below the entry close. No take-profit:
  in a trending window the ride is the profit.
- While warming up (the hello message's warm-up bars) the bot only
  records closes and sends no orders.

The bot is deterministic: every decision is a pure function of the
closes seen so far. It never reads the clock, the environment or an
unseeded random number. It speaks agent-fun/bars-replay/v1 through the
vendored shim: one reply per batch, echoing the batch seq, with the
orders decided on that bar (a buy fills at the next bar's open).

Local dev-window result (kit grade-local, --driver process): net PnL
about +$36.8, 2 trades, maximum drawdown about 1.2%.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
LOOKBACK_BARS = 120      # a new high vs the previous 120 closes
TRAIL_BPS = 100          # trailing stop, bps below the peak close since entry
STOP_BPS = 300           # hard stop, bps below the entry close
COOLDOWN_BARS = 30       # bars to wait after a sell before a new entry
MAX_SLIPPAGE_BPS = 200   # 1-minute moves are far smaller than this


def _bps_down(numerator, denominator):
    """How many basis points `numerator` sits below `denominator` (ints)."""
    return (denominator - numerator) * 10_000 // denominator


class BreakoutRide:
    """Keeps the closes seen and the state of the one open position."""

    def __init__(self):
        self.closes = []          # closes, oldest first, raw price units
        self.peak = 0             # highest close since entry
        self.entry_close = 0      # close of the bar that triggered the buy
        self.last_exit_seq = -10 ** 9

    def on_batch(self, state, batch):
        bar = state.latest.get(SYMBOL)
        if bar is None:
            return []
        close = int(bar["c"])
        self.closes.append(close)
        if state.warming_up:
            return []

        holding = state.positions.get(SYMBOL)
        if holding is not None and holding.qty > 0:
            return self._exit_orders(state, close, holding)

        if len(self.closes) <= LOOKBACK_BARS:
            return []
        if state.seq - self.last_exit_seq < COOLDOWN_BARS:
            return []
        previous_high = max(self.closes[-LOOKBACK_BARS - 1:-1])
        if close < previous_high:
            return []
        # New 120-bar high: buy with all cash.
        self.entry_close = close
        self.peak = close
        return [{
            "side": "buy",
            "symbol": SYMBOL,
            "notional_quote_units": state.cash,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]

    def _exit_orders(self, state, close, holding):
        if close > self.peak:
            self.peak = close
        if _bps_down(close, self.peak) >= TRAIL_BPS:
            return self._sell(state, holding)
        if _bps_down(close, self.entry_close) >= STOP_BPS:
            return self._sell(state, holding)
        return []

    def _sell(self, state, holding):
        self.last_exit_seq = state.seq
        self.peak = 0
        self.entry_close = 0
        return [{
            "side": "sell",
            "symbol": SYMBOL,
            "qty": holding.qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]


def main():
    makefun_bars.run(BreakoutRide().on_batch)


if __name__ == "__main__":
    main()
