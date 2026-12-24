# Execution Fidelity, Risk Guardrails & Fast Local Corpus Stack

## 1. Full Execution Cost Stack (Why Flat-Slippage Backtests Lie)
```text
One-Way Cost = Explicit Fees + Dynamic Half-Spread + (Latency * Price Velocity) + Market Impact + Carry/Financing
```
* **Dynamic spreads:** Widen `2–15×` across rollover windows, holiday half-days, opens, and major macro releases.
* **Stop asymmetry:** Stop slippage is **left-skewed** (triggers during one-sided flow); never model stops with symmetric random noise.
* **Passive limit trap:** Assume price must trade strictly through your limit or clear pessimistic back-of-queue volume (every new add and cancel assumed behind you on aggregate L2 data). Validate alpha on **aggressive taker fills** first.
* **Stress ladders:** Evaluate `0×` (sanity check), `1×`, `1.5×`, and `2×` friction plus latency sweeps (`50 ms` to `5 s`) and partial-fill drops.
* **Live-forward shadow diff:** Stream real production ticks without sending orders; diff live-logged BBO timing & fills against offline event-replay (`NautilusTrader`, `hftbacktest`, etc.) every day.

## 2. Generic Automated-Account Risk Checklist
1. **Exchange-resting server-side `SL` / `OCO` brackets on every entry** — never trust software-only flatten loops (local data bridges disconnect!).
2. **Stale-feed kill-switch** — block new entries/flips whenever BBO/L2 heartbeat lags (`> 10 s`).
3. **Hard daily realized + unrealized auto-lock** until session reset (protects both daily-loss and consistency caps).
4. **Holiday early-close & rollover overrides** encoded explicitly in UTC/exchange timezone, never assumed.
5. **Cross-account hedging / min-hold compliance** verified against each venue's exact Terms before any live order.

## 3. Fast Local Multi-GB Research Corpus Stack (No Cloud Bloat)
Stop stuffing gigabytes of PDFs, books, and logs into LLM context windows or brute-force scanning disk on every prompt:
* **Zero-dependency starting point (`< 10 ms`):** Built-in **Python `sqlite3` `FTS5`** (indexes tens of thousands of Markdown/receipt/doc chunks locally in one portable file).
* **Scale-up lexical / trigram:** `quickwit-oss/tantivy` (Rust BM25, mmap) or `sourcegraph/zoekt` (code/regex trigrams).
* **Disk-backed hybrid vectors:** `lancedb/lancedb` (columnar Lance mmap, small RAM) or `StarTrail-org/LEANN` (pruned-graph storage savings when disk is tight).
* **Long math-heavy books & filings:** `VectifyAI/PageIndex` (vectorless hierarchical TOC tree index preserving equations & tables) + `opendatalab/MinerU` or `datalab-to/marker` for PDF conversion + `cocoindex-io/cocoindex` for hash-based incremental ETL.
