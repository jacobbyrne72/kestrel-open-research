# Multi-Agent Prover-Worker Quant Workflow

Running frontier AI agents 24/7 on paid subscriptions burns quota rapidly and still produces silent quantitative bugs (lookahead leaks, zero-fee assumptions, wrong session calendars). This architecture separates **judgment**, **drafting**, **verification**, and **compute** so Python enforces correctness at `$0` polling cost.

## Five-Layer Design

### 1. Architect / Prover (Low-Volume Frontier Model)
- Writes one falsifiable hypothesis at a time (mechanism, expected cost drag, kill condition).
- Authors **immutable `pytest` proof tests** *before* dispatching code generation (including lookahead tests, missing-bar tests, and sealed-date checks).
- Reviews **only pre-passing `git diff` patches** and edge-case math after deterministic gates succeed.

### 2. Free-Model Worker Pool (`$0/token` OpenAI-Compatible Router)
- Drafts boilerplate ETL scripts, parsers, unit-test helpers, and documentation across rotating free developer tiers behind a unified local router.
- **Model-family rotation on retry:** if model family A fails `pytest`, the watchdog passes the exact traceback to model family B rather than letting one weak model loop on its own mistake.
- **Hard security rule:** free/community routers receive **only public code, public papers, and generic schemas** — never `.env` files, credentials, account numbers, or private strategy parameters.

### 3. Local Deterministic Gatekeeper (`$0` Polling)
- Polling workers inside an LLM loop reloads the entire workspace context every few minutes and burns subscription quota.
- Move polling into a local Python watchdog using isolated **git worktrees** per task:
  1. Syntax & AST hygiene parse.
  2. Regex/AST firewall blocking edits to `tests/`, forbidden sealed-date strings, or credential env reads.
  3. Execution of the immutable `pytest` proof suite.
- Only tasks passing all 3 gates surface to the Architect.

### 4. Real-Data Compute (`allow_synthetic_fallback = false`)
- GPU compute clusters (e.g., Colab/local GPU) must **fail closed to idle (`0.00 CU/hr`)** when no real dataset is bound.
- Never replace a missing `.parquet` / `.npz` feed with synthetic Gaussian or Student-t dummy generators — synthetic sweeps burn real compute and prove nothing about live microstructure.
- Every download/export call must check return codes, retry with backoff, and salvage valid local artifacts before marking jobs failed.

### 5. Forward Shadow & Deterministic Risk Envelope
- Survivors advance strictly into **forward paper/shadow telemetry** with realistic BBO fills, exchange fees, latency drift checks, and holiday/early-close calendar guards.
- Risk rules (daily loss limits, trailing drawdowns, flat deadlines, inactivity rules, hard kill switches) execute in deterministic code. Models may rank setups in shadow; they **never** place orders or bypass halts.

## Reference Implementation

See [`../code/free_swarm_prover_template.py`](../code/free_swarm_prover_template.py) for a clean, standalone starting skeleton (zero credentials, zero external deps beyond Python stdlib + `httpx` + `pytest`).
