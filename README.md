# Kestrel Open Research — Multi-Agent Quant Engineering & Falsification Stack

Public engineering documentation, AI research tooling, sanitized falsification logs, and zero-leak performance tear-sheet exporters from the Kestrel research framework.

> **Disclaimer:** Strictly educational quantitative systems engineering and software research. Contains **zero live trading signals, zero investment recommendations, zero proprietary live alpha parameters, zero credentials, and zero capital solicitation.** Most quantitative trading hypotheses fail once realistic spreads, fees, slippage, latency, and out-of-sample testing are applied.

## Repository Map

| Path | What's Inside |
|---|---|
| `docs/multi_agent_prover_workflow.md` | How to pair low-volume frontier reasoning ("Architect/Prover") with rotating `$0` free-model workers, local Python/AST/pytest gates, and real-data GPU compute |
| `docs/l2_self_discovery_architecture.md` | Blueprint for turning raw Level-2 order-book feeds into statistically validated, non-overfit hypotheses without blind black-box curve fitting |
| `docs/falsification_graveyard.md` | Sanitized post-mortems of popular retail and academic hypotheses tested and rejected net of realistic stressed costs |
| `docs/free_quota_pool_catalog.md` | Late-2026 catalog of free/daily-reset LLM developer tiers, privacy guardrails, and retired endpoints to avoid |
| `docs/execution_and_speed_stack.md` | Fast local search/indexing engines (SQLite FTS5, Tantivy, LanceDB, incremental ingestion) for multi-GB research corpora |
| `docs/verified_benchmarks.md` | Reality-check comparison of short-window leaderboard hype vs. multi-year out-of-sample drawdowns and Sharpe ratios |
| `code/free_swarm_prover_template.py` | Standalone reference skeleton: isolated git worktree dispatcher + AST hygiene firewall + immutable `pytest` gatekeeper + model-family rotation |
| `code/kestrel_corpus_fts.py` | Stdlib SQLite FTS5 indexer & query CLI for fast local full-text search over large Markdown/paper/equation corpora |
| `code/publish_public_tearsheet.py` | Fail-closed static HTML tear-sheet + salted SHA-256 daily return commitment exporter (blocks secrets, emails, wallets, and sub-minute timestamps) |
| `code/zarattini_public_baseline_qc.py` | Clean QuantConnect public-paper baseline implementation with conservative fee and slippage models (academic baseline only — zero private alpha) |
| `data/public_leaderboard_benchmarks.json` | Curated public track-record benchmark directory and anti-blow-up evaluation criteria |
| `showcase/index.html` | Static visual tear sheet preview (daily aggregates & public benchmark comparisons only — zero code, zero fills, zero entry rules) |

## Core Architecture

```mermaid
flowchart LR
    A["Architect / Prover (Frontier Model)"] --> B["Immutable Pytest Spec + Date-Seal Firewall"]
    B --> C["Rotating Free-Model Workers ($0 OpenAI-Compatible Pool)"]
    C --> D["Local Python Watchdog (AST + Seal + Pytest, $0 Polling)"]
    D -->|Fail: traceback| C
    D -->|Pass| E["Real-Data GPU Sweeps (No Synthetic Fallback)"]
    E --> F["2x Costs + Placebo + DSR/PBO + Replay Parity"]
    F --> G["Forward Shadow Paper Ledger (Deterministic Risk Limits)"]
    G --> H["Zero-Leak Public Aggregate Tear Sheet"]
```

## Non-Negotiable Engineering Rules

1. **LLMs never submit live orders or override risk limits.** Sizing, drawdown halts, holiday flat windows, and execution permissions remain 100% deterministic code.
2. **Real data only (`allow_synthetic_fallback = false`).** If a real dataset isn't bound, GPU compute pauses instead of burning compute units on dummy simulations.
3. **Strict bitemporal seals.** Development, validation, and vault windows are physically separated before parameter sweeps begin.
4. **Cost-first falsification.** Every idea is tested against stressed 2x spreads/fees/slippage, placebo permutations, and multiple-testing adjustments (DSR/PBO).
5. **Privacy on third-party free tiers.** Only public papers, schemas, and generic boilerplate ever touch external free-model routers — never API keys, account IDs, or private strategies.

## License

MIT — see [LICENSE](LICENSE).
