# region imports
from AlgorithmImports import *
# endregion

"""Public Paper Baseline Benchmark for QuantConnect Free Node ($0) — Zarattini Noise-Area + VWAP.

IMPORTANT IP NOTICE:
- Implements ONLY the publicly published Zarattini et al. intraday Noise-Area + session-VWAP
  momentum baseline on CME Micro E-mini Nasdaq-100 (`MNQ`) for apples-to-apples leaderboard
  comparison on QuantConnect Free Node (`$0`, Minute resolution).
- Contains ZERO proprietary Kestrel risk overlays, cross-venue carry allocators, macro/event
  shields, or sizing algorithms.
- TO SHARE RESULTS WITHOUT EXPOSING CODE: On the completed QuantConnect backtest page,
  click Share -> select Statistics / Equity Curve Only (uncheck Include Code).

Verified QuantConnect /strategies Comparison Reference (captured 2026-12-23, slippage unstated):
  - #41  Liquidity Effect In Stocks       (true 5Y OOS): -1.71% CAGR | -0.20 5Y SR | 57.3% DD
  - #381 ETF Mean Reversion               (true 5Y OOS): -2.26% CAGR | -0.31 5Y SR | 47.5% DD
  - #246 SVXY/UVXY Switching              (true 5Y OOS): 15.47% CAGR |  0.52 5Y SR | 22.4% DD
  - #72  Monthly Macro Factor Rotation    (IS pre-Sep24):21.06% CAGR |  0.60 5Y SR | 45.8% DD (-0.43 1Y)
  - #716 SMC Fibonacci                    (IS pre-Aug26):29.22% CAGR |  1.11 5Y SR | 31.8% DD (0.01 1Y)
  - #610 XAUUSD Squeeze ($0 fees!)        (IS pre-Jun26):91.31% CAGR |  1.68 5Y SR | 42.3% DD
"""

from collections import defaultdict, deque


class ConservativeMnqFeeModel(FeeModel):
    """All-in CME micro + clearing + NFA commission ($0.62/side default, scalable by cost_mult)."""

    def __init__(self, per_contract_side_usd: float = 0.62, cost_mult: float = 1.0):
        self.per_contract_side_usd = float(per_contract_side_usd)
        self.cost_mult = float(cost_mult)

    def GetOrderFee(self, parameters):
        qty = abs(float(parameters.Order.Quantity))
        fee = qty * self.per_contract_side_usd * self.cost_mult
        return OrderFee(CashAmount(fee, "USD"))


class ConservativeBpsSlippageModel:
    """Adverse taker slippage in basis points per side (scaled by cost_mult)."""

    def __init__(self, bps_per_side: float = 0.50, cost_mult: float = 1.0):
        self.bps_per_side = float(bps_per_side)
        self.cost_mult = float(cost_mult)

    def GetSlippageApproximation(self, asset, order):
        return float(asset.Price) * (self.bps_per_side * self.cost_mult / 10_000.0)


class PublicNoiseAreaVwapBaseline(QCAlgorithm):
    """Strictly causal 14-day Noise-Area + cumulative RTH VWAP baseline on 1 MNQ (zero overnight)."""

    LOOKBACK_DAYS = 14
    CHECK_MINS = tuple(9 * 60 + 30 + 30 * k for k in range(1, 13))  # 10:00..15:30 ET
    LAST_ENTRY_MIN = 15 * 60                                        # 15:00 ET
    NORMAL_FLAT_MIN = 15 * 60 + 55                                  # 15:55 ET
    EARLY_CLOSE_FLAT_MIN = 13 * 60 + 0                              # Dec 24 early close guard

    def Initialize(self):
        # Set cost_mult = 2.0 to stress-test 2x friction (Kestrel survival gate).
        self.cost_mult = float(self.GetParameter("cost_mult") or 2.0)
        self.contracts = int(self.GetParameter("contracts") or 1)

        self.SetStartDate(2022, 1, 1)
        self.SetEndDate(2024, 12, 31)
        self.SetCash(150_000)
        self.SetTimeZone(TimeZones.NewYork)

        fut = self.AddFuture(
            Futures.Indices.MicroNASDAQ100EMini,
            Resolution.Minute,
            extendedMarketHours=False,
        )
        fut.SetFilter(0, 120)
        self.future_symbol = fut.Symbol
        self.active_contract = None

        self.hist_abs_moves = {m: deque(maxlen=self.LOOKBACK_DAYS) for m in self.CHECK_MINS}
        self.current_date = None
        self.rth_open = None
        self.cum_pv = 0.0
        self.cum_v = 0.0
        self.day_abs_moves = {}
        self.checked_today = set()
        self.last_logged_cost_mult = self.cost_mult

    def OnSecuritiesChanged(self, changes):
        for sec in changes.AddedSecurities:
            if sec.Type == SecurityType.Future and sec.Symbol != self.future_symbol:
                sec.SetFeeModel(ConservativeMnqFeeModel(0.62, self.cost_mult))
                sec.SetSlippageModel(ConservativeBpsSlippageModel(0.50, self.cost_mult))

    def _select_front_contract(self, slice_data):
        chain = slice_data.FutureChains.get(self.future_symbol)
        if not chain:
            return self.active_contract
        liquid = [c for c in chain if c.Expiry.date() > self.Time.date()]
        if not liquid:
            return self.active_contract
        liquid.sort(key=lambda c: c.Expiry)
        return liquid[0].Symbol

    def _finalize_day(self):
        if self.current_date is None:
            return
        for m, mv in self.day_abs_moves.items():
            self.hist_abs_moves[m].append(mv)
        self.day_abs_moves = {}
        self.checked_today = set()
        self.rth_open = None
        self.cum_pv = 0.0
        self.cum_v = 0.0

    def _flat_minute_for_date(self, d):
        if d.month == 12 and d.day == 24:
            return self.EARLY_CLOSE_FLAT_MIN
        return self.NORMAL_FLAT_MIN

    def OnData(self, data):
        t = self.Time
        d = t.date()
        min_et = t.hour * 60 + t.minute

        if self.current_date != d:
            self._finalize_day()
            self.current_date = d

        # Resolve front-month MNQ contract (flatten old contract if rolled)
        front = self._select_front_contract(data)
        if front is None:
            return
        if self.active_contract is not None and front != self.active_contract:
            if self.Portfolio[self.active_contract].Invested:
                self.Liquidate(self.active_contract, tag="CONTRACT_ROLL_FLAT")
        self.active_contract = front

        bar = data.Bars.get(self.active_contract)
        if bar is None:
            return

        # Enforce hard EOD flatten (zero overnight exposure)
        if min_et >= self._flat_minute_for_date(d):
            if self.Portfolio[self.active_contract].Invested:
                self.Liquidate(self.active_contract, tag="EOD_HARD_FLAT")
            return

        if min_et < 9 * 60 + 30:
            return

        if self.rth_open is None:
            self.rth_open = float(bar.Open)

        typical = (float(bar.High) + float(bar.Low) + float(bar.Close)) / 3.0
        vol = max(float(bar.Volume), 0.0)
        self.cum_pv += typical * vol
        self.cum_v += vol

        if min_et not in self.CHECK_MINS or min_et in self.checked_today:
            return
        self.checked_today.add(min_et)

        close_px = float(bar.Close)
        if self.rth_open <= 0 or self.cum_v <= 0:
            return

        self.day_abs_moves[min_et] = abs(close_px / self.rth_open - 1.0)
        if len(self.hist_abs_moves[min_et]) < self.LOOKBACK_DAYS:
            return

        noise_14 = sum(self.hist_abs_moves[min_et]) / self.LOOKBACK_DAYS
        ub = self.rth_open * (1.0 + noise_14)
        lb = self.rth_open * (1.0 - noise_14)
        vwap = self.cum_pv / self.cum_v
        qty = self.Portfolio[self.active_contract].Quantity

        # Exits (10:00..15:30 ET)
        if qty > 0 and (close_px < vwap or close_px < ub):
            self.Liquidate(self.active_contract, tag="EXIT_LONG")
            return
        if qty < 0 and (close_px > vwap or close_px > lb):
            self.Liquidate(self.active_contract, tag="EXIT_SHORT")
            return

        # Entries (10:00..15:00 ET)
        if qty == 0 and min_et <= self.LAST_ENTRY_MIN:
            if close_px > ub and close_px > vwap:
                self.MarketOrder(self.active_contract, self.contracts, tag="ENTER_LONG")
            elif close_px < lb and close_px < vwap:
                self.MarketOrder(self.active_contract, -self.contracts, tag="ENTER_SHORT")

    def OnEndOfAlgorithm(self):
        self._finalize_day()
        self.Log(
            f"PublicNoiseAreaVwapBaseline complete | cost_mult={self.last_logged_cost_mult}x "
            f"| contracts={self.contracts} | final_equity={self.Portfolio.TotalPortfolioValue:.2f}"
        )
