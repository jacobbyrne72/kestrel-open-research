# Verified Track-Record Benchmarks & Anti-Blow-Up Filters

> **Why this matters:** Public leaderboards routinely showcase short-window returns, blended in-sample backtests, zero-fee assumptions, or martingale curves that eventually blow up. Rank every external system by **auditability and survival** first.

## Anti-Blow-Up Screening Rules
* Require **>= 24 months** live/broker-verified history (prefer >= 36 months across volatility regimes).
* Reject **martingale, grid, averaging-down, or unbounded-tail** profiles: flag smooth balance curves with deep floating-equity dips or `95%` win-rate profiles.
* Require **max DD < 20%**, **Calmar > 1.0**, **Profit Factor > 1.3 net of costs**, and no single month > 40% of total profit.
* Strictly separate **Historical Backtest** vs **Forward Paper/Shadow** vs **Verified Live Capital**.

## Platform Legitimacy Ranking
| Tier | Platform | Verification & Why It Matters | Key Caveat |
|---|---|---|---|
| **Tier 1** | **BarclayHedge CTA / Managed Futures** | Composite regulated-fund indices (cross-check NFA BASIC). Realistic long-run systematic CTA Sharpe is ~`0.6–1.2` net. | Reporting/survivorship bias in indices. |
| **Tier 1** | **Darwinex / DARWINIA** | Broker-executed fills, **VaR-normalized (6.5%/mo target)**, hides underlying live trades to deter copy-bots. | Best retail-accessible anti-blow-up benchmark. |
| **Tier 2** | **Collective2** *(AutoTrade-verified only)* | Sub-set with live broker-verified follower fills. | Filter out sim-only & high-DD curves; visible fills can leak fast strategies. |
| **Tier 2** | **Hyperliquid Vaults / HLP** | Immutable public on-chain fills, equity curves, and lockup rules. | Liquidation-absorption tail risk during extreme cascades. |
| **Tier 3** | **Myfxbook / SignalStart** *(strict filter)* | Investor-read verification (require **both** Track Record & Trading Privileges green checks, Real account only). | Heavily polluted by grid/martingale accounts; copy slippage erases tight scalpers. |
| **Tier 4** | **Prop-Firm Leaderboards** | Top-payout snapshots only (**no failed-account denominator**). | Severe survivorship bias — marketing leads, not expected Sharpe. |
| **Benchmarks** | **WorldQuant BRAIN / Numerai Models / QuantConnect** | Competition & simulation engines (`CORR`/`MMC`, turnover, fitness, `PSR`/`DSR`). | Not apples-to-apples with leveraged intraday futures/FX execution. |

## Observed Public Leaderboard Reality Check (QuantConnect `/strategies`, Dec 23, 2026)
Public cards prominently highlight **3-month OOS Sharpes (`3.02–5.61`)**. Checking the full **5-year** stats (slippage **not stated** on all 6) tells a very different story:

| Strategy | Asset Class | 5Y CAGR | Sharpe (`5Y / 1Y / 3M`) | 5Y Max DD | Fees & Window Reality |
|---|---|---|---|---|---|
| `#41` Liquidity Effect In Stocks | US Small-Cap L/S | `-1.71%` | `-0.20 / 0.70 / 5.61` | `57.3%` | `$1,239` fees; true 5Y OOS (2016) |
| `#381` ETF Mean Reversion | US ETFs | `-2.26%` | `-0.31 / 1.71 / 3.22` | `47.5%` | `$45,483` fees; true 5Y OOS (2019) |
| `#610` XAUUSD Squeeze | Gold CFD | `91.31%` | `1.68 / 3.43 / 3.02` | `42.3%` | **`$0.00` fees**; IS pre-Jun 2026 |
| `#246` SVXY/UVXY Switching | VIX ETPs | `15.47%` | `0.52 / 0.56 / 3.15` | `22.4%` | True 5Y OOS (2018) |
| `#716` SMC Fibonacci | ETFs + Crypto | `29.22%` | `1.11 / 0.01 / 4.42` | `31.8%` | `$3,638` fees; IS pre-Aug 2026 |
| `#72` Monthly Macro Rotation | SPY/GLD/BND/BTC | `21.06%` | `0.60 / -0.43 / -0.43` | `45.8%` | `$4,454` fees; IS pre-Sep 2024 |

*How to share QuantConnect results without exposing code:* Run a public-paper baseline on a Free Node, then select **Statistics / Equity Curve Only** (uncheck `Include Code`) in `Share` — and never upload proprietary live formulas to external clouds.

## Tamper-Evident Public Track Records (Zero Code Exposed)
* Publish **only** daily aggregate net `%` returns plus a **salted `SHA-256`** hash of the hidden daily trade ledger to a clean separate public repo (salting stops brute-force guessing on low trade counts).
* Never expose sub-minute timestamps, entry/exit formulas, raw `.parquet`/`.json` trade logs, API keys, or live wallet addresses.
