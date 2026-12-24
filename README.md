# Kestrel Open Research

Notes, tooling, and backtest post-mortems from building a systematic intraday research stack across futures, FX, and crypto.

Most trading ideas look great on a chart and fall apart once you charge realistic spreads, slippage, fees, and a proper out-of-sample test. This repo collects the plumbing I use to test ideas quickly, kill the bad ones early, and stop paying API bills just to watch agents sit idle.

*(Research & software notes — not financial advice.)*

**Community:** Join the [Trench Quants Discord](https://discord.gg/2thJwDnR5E) to follow the build logs, killed-strategy write-ups, and quant tooling discussion.

## What's Inside

- **`code/free_swarm_prover_template.py`** — Isolated git worktree runner pairing a local AST + `pytest` gate with rotating free-tier LLM workers.
- **`code/kestrel_corpus_fts.py`** — Lightweight stdlib SQLite FTS5 indexer for searching big folders of Markdown notes, papers, and equations locally.
- **`code/publish_public_tearsheet.py`** — Generates a static HTML tear sheet and hashed daily return commitment from aggregate results.
- **`code/zarattini_public_baseline_qc.py`** — Clean QuantConnect baseline of the published intraday momentum paper with conservative fees and slippage.
- **`docs/falsification_graveyard.md`** — Post-mortems of ideas that failed net of 2× stressed costs and placebo checks (out of 338 logged tests).
- **`docs/multi_agent_prover_workflow.md`** — How the split between planning models, free worker pools, and deterministic Python gates keeps token spend low.
- **`docs/l2_self_discovery_architecture.md`** — Design notes for turning Level-2 order-book feeds into testable hypotheses without overfitting.
- **`docs/free_quota_pool_catalog.md`** — Working notes on late-2026 free LLM developer tiers and which endpoints broke or retired.
- **`docs/execution_and_speed_stack.md`** — Local indexing and search benchmarks (SQLite FTS5, Tantivy, LanceDB) for large research directories.
- **`docs/verified_benchmarks.md`** — Comparing short leaderboard curves against multi-year out-of-sample Sharpe and drawdown.
- **`data/public_leaderboard_benchmarks.json`** & **`showcase/index.html`** — Reference benchmarks and static tear-sheet preview.

## How the Loop Works

```mermaid
flowchart LR
    A["Spec & Rules"] --> B["Pytest + Date-Seal Gate"]
    B --> C["Worker Pool (Free Tiers)"]
    C --> D["Local Check (AST + Tests)"]
    D -->|Fail| C
    D -->|Pass| E["Real-Data Backtest / GPU"]
    E --> F["2x Costs + Placebo + DSR/PBO"]
    F --> G["Paper Shadow Ledger"]
```

## Ground Rules

- **Deterministic risk, never LLM orders.** Position limits, stops, halts, and holiday closes live in plain code.
- **No synthetic fallbacks.** If real market data isn't wired up, the job stops instead of running fake simulations.
- **Split discipline.** Development and holdout windows stay separated before sweeps start.
- **Costs first.** Every backtest gets hit with 2× realistic spread/fee/slippage stress plus a shift placebo before anything moves forward.

## License

MIT — see [LICENSE](LICENSE).
