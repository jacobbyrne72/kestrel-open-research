# Blueprint: Self-Discovering Quant Edges on Raw L2 Order-Book Data (Without Overfitting)

A common trap in AI-assisted quant research is plugging raw Level-2 order-book ticks straight into a black-box model and asking it to "find profitable trades." On financial time series with tiny signal-to-noise ratios, unconstrained search almost always memorizes bid-ask bounce, clock luck, or lookahead artifacts.

This blueprint describes a disciplined, automated loop for turning raw L2 data into **genuinely validated hypotheses** — keeping the *mechanism discovery* systematic while ensuring most false ideas die cheaply.

## Why Naive "Feed L2 to ML" Fails
- **Microstructure illusions:** Naive mid-price labels ignore queue position, spread crossing, and adverse selection when limit orders actually fill.
- **Multiple-testing mirage:** Testing 10,000 raw L2 feature combinations guarantees dozens of `Sharpe > 2.5` curves by pure chance.
- **Temporal leakage:** Computing rolling volatility, z-scores, or session highs across train/test boundaries turns noise into fake certainty.

## The 7-Stage Automated Discovery Loop

```mermaid
flowchart TD
    A["1. Raw L2 Capture (Timestamped Quotes + Depth + Trades)"] --> B["2. Causal Microstructure Feature Store"]
    B --> C["3. Strict Bitemporal Seal (DEV / VAL / VAULT)"]
    C --> D["4. Cost-First Labeler (Real Spread + Fees + Latency)"]
    D --> E["5. Hypothesis Proposers (Simple Sparse Rules First)"]
    E --> F["6. Kill Gauntlet (2x Costs + Placebo + DSR/PBO)"]
    F -->|Reject ~95%+| G["Falsification Graveyard (Memory)"]
    F -->|Survive| H["7. Event-Driven Replay + Forward Shadow Paper"]
```

### Stage 1 — Data Hygiene & Receipt Logging
- Store raw L2 snapshots/updates in immutable Parquet/columnar partitions with exchange timestamps, local receipt timestamps, sequence gap flags, and feed health metadata.
- Track total events, dropped-tick windows, and contract-roll boundaries explicitly so the discovery engine never trains through broken feeds.

### Stage 2 — Causal Microstructure Feature Library
Start from **interpretable, economically grounded** primitives rather than raw pixel/matrix dumps:
- Multi-level Order-Flow Imbalance (OFI) and cancel/add asymmetry.
- Weighted micro-price vs mid-price divergence and book slope/resilience.
- Realized spread & adverse-selection markouts at fixed horizons (`+1s`, `+5s`, `+30s`, `+5m`).
- Session/auction regime features (opening drive, fixing/settlement windows, close imbalance, thin-liquidity holiday flags).
- Strictly **causal** rolling windows (computed using only past observations available before decision timestamp `t`).

### Stage 3 — Hard Bitemporal Seal
- Physically freeze **DEV** (research/feature selection), **VAL** (untouched out-of-sample check), and **VAULT** (one-shot final test).
- Enforce the cutoff date in code/AST tests so automated agents cannot accidentally peek forward.

### Stage 4 — Cost-First Labeling (No Mid-Price Fantasy)
- Label targets strictly net of **executable bid/ask fills**, commissions, exchange/maker-taker fees, realistic latency delay (e.g. `50–250 ms` adverse drift), and stressed `2x` friction.
- For passive limit orders, model queue position & adverse selection explicitly (do not assume every touch fills).

### Stage 5 — Sparse Hypothesis Generation
- Use AI agents to propose **simple, 2-to-4-parameter structural mechanisms** linked to real market plumbing (who is forced to trade, when, and why?).
- Record every single trial into an append-only **trial counter** so multiple-testing penalties stay honest.

### Stage 6 — Automated Kill Gauntlet
Reject automatically unless **all** pass on `DEV`:
1. Positive net expectancy at **2x stressed costs**.
2. Beats **time-shifted / randomized-timestamp placebo** null distributions (e.g., 1,000–10,000 permutations).
3. Passes **Deflated Sharpe Ratio (DSR)** and **CSCV Probability of Backtest Overfitting (PBO)** adjusted for cumulative trial count `N`.
4. Parameter stability across neighboring settings (no razor-thin spike).
5. Cross-regime survival (doesn't rely on a single macro crash or week).

Failed ideas go straight into the **falsification graveyard** with exact failure mode so agents never endlessly rediscover dead hypotheses.

### Stage 7 — Replay Parity & Forward Shadow
- Re-run surviving rules through an independent **event-driven simulator** (e.g., NautilusTrader or tick replay) to verify exact fill parity against vectorized backtests.
- Promote only into **forward paper/shadow mode** on live incoming L2 data to measure empirical implementation shortfall (`live_fill - backtest_model`) across real sessions before any real capital is ever considered.

## Feedback Loop ("How It Learns")
Instead of retraining weights blindly every night, Kestrel "learns" at the **research-program level**:
- **Structured memory** stores what mechanisms worked, which cost models killed retail myths, and which L2 regimes have thin liquidity.
- **Next-cycle proposals** read the graveyard + empirical live markout residuals first, focusing compute on unexplained microstructure anomalies rather than repeating rejected ideas.
