# Free AI Quota Pool Catalog (Late-December 2026 Baseline)

> **Public-safe reference guide only — contains zero API keys, zero personal data, and zero billing identifiers.** Free-tier caps, model slugs, and retirement dates shift weekly; always probe `GET /v1/models` and filter strictly for explicit free routes before running automated loops.

## Safety Rules Before Pooling Any Endpoint
1. **Quarantine paid / card-attached keys** out of automated free pools (keep pure PAYG lab keys and any key with a card attached for verification strictly separated).
2. **Deduplicate `.env` keys properly:** rename duplicate variable names with `_2`, `_3` suffixes instead of letting standard `.env` parsers overwrite extra keys.
3. **Public data only on third-party free routers:** route arXiv papers, public docs, and open-source diffs — keep private code, credentials, and personal identifiers off free community relays.
4. **Always cap runs explicitly** (`max_completion_tokens`, positive `--max-cost`, hard request timeouts, closed piped stdin for headless CLI calls on Windows).

## Tier A — Official Labs & Cloud Hardware Free Tiers
| Provider | OpenAI-Compatible Base URL | Baseline Free Notes (Dec 2026) |
|---|---|---|
| Google AI Studio | `https://generativelanguage.googleapis.com/v1beta/openai/` | Limits enforced per **cloud project**, not per key; unbilled free tier may log prompts. |
| Cerebras | `https://api.cerebras.ai/v1` | Always pass explicit `max_completion_tokens` (avoids 16K pre-reservation `429`s). |
| Groq | `https://api.groq.com/openai/v1` | Per-model daily caps tightened Dec 14, 2026; rotate multiple models; keep shared system prefixes cached. |
| SambaNova | `https://api.sambanova.ai/v1` | Free only while **no** card is linked to the org. |
| NVIDIA NIM | `https://integrate.api.nvidia.com/v1` | Non-commercial prototyping tier (~40 RPM across hosted open models). |
| Scaleway Generative APIs | `https://api.scaleway.ai/v1` | EU-hosted starter free token allowance on open weights. |
| AxForge | `https://api.axforge.ai/v1` | EU-hosted monthly free token allowance. |
| Cloudflare Workers AI | `https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1` | 10,000 free Neurons/day (`00:00 UTC` reset). |
| Z.ai (Zhipu) | `https://api.z.ai/api/paas/v4` | Permanent `$0` flash model variants (`glm-*-flash`). |
| LongCat | `https://api.longcat.chat/openai/v1` | Free signup tokens per account on LongCat endpoints. |
| Typhoon | `https://api.opentyphoon.ai/v1` | Permanent free research tier (no card). |
| SiliconFlow | `https://api.siliconflow.com/v1` | Free non-Pro small open models, `bge-m3` embeddings, and rerankers. |
| Cohere (Trial) | `https://api.cohere.ai/compatibility/v1` | No-card trial key (~1,000 calls/mo, 20 RPM) incl. Embed & Rerank. |
| OVHcloud AI Endpoints | `https://oai.endpoints.kepler.ai.cloud.ovh.net/v1` | Region-specific endpoint; check console free/alpha router tiers. |

## Tier B — Embeddings, Reranking & Zero-Output-Token Decisions
* **Voyage AI** (`https://api.voyageai.com/v1`): generous free token tiers per embedding/rerank model for large textbook/doc indexing.
* **Jina AI** (`https://api.jina.ai/v1`, Reader: `https://r.jina.ai/`): free signup tokens + Markdown URL reader.
* **TypeSafe Decision Models** (`https://api.typesafe.ai/v1`): calibrated bounded-output decision calls (replace brittle LLM parsing).

## Tier C — Explicit-Free Multi-Model Routers (Filter Strictly for `$0` Slugs)
* **TokenRouter** (`https://api.tokenrouter.com/v1`): explicit `-free` slugs (e.g., `deepseek/deepseek-v4.1-flash-1214-free`; note older `1017-free` retired Dec 2026). Fast single-turn; watch latency on multi-turn tool loops.
* **APInex** (`https://api.apinex.bond/v1`): explicit `free/*` slugs + daily dashboard check-in tier.
* **Kilo Code** (`https://api.kilo.ai/api/openrouter`): explicit `kilo-auto/free` and `*:free` routes.
* **ZenMux** (`https://zenmux.ai/api/v1`): explicit `-free` routes only.
* **OpenRouter** (`https://openrouter.ai/api/v1`): `openrouter/free` / `:free` slugs (50 RPD free; higher after one-time `$10` lifetime credit purchase — never let balance go negative).
* **AnyRouter** (`https://anyrouter.dev/api/v1`), **xKiro** (`https://api.xkiro.com/v1`), **Waterfall** (`https://api.getwaterfall.org/v1` with `routing_strategy: "free_smart"`), **DGrid** (`https://api.dgrid.ai/v1`), **OpenCode Zen** (`https://opencode.ai/zen/v1`), **Routeway**, **Naga**, **ElectronHub**, **Pollinations**, **LLM7**, **CheapLLM**.

## Retired / Dead Free Tiers (Remove From Free Configs — Dec 2026)
* **GitHub Models** (`models.github.ai`) — retired Jul 30, 2026.
* **Mistral Free API Mode** (`api.mistral.ai`) — retired/billing-gated (Codestral free endpoint retired Nov 30, 2026).
* **Chutes.ai** free 200 RPD — discontinued Mar 15, 2026.
* **Hetzner Inference** free experiment — closed Dec 8, 2026.
* **Hugging Face free monthly inference credits** / **Ollama Cloud** — no longer free-credit tiers.
* **Dead/depleted gateways:** Mindshub, Subquadratic, Entrim, Gonka Broker, Mercury free quota, Kenari free slug, Clod (requires top-up), Pendra (needs self-hosted worker).

## Prover -> Free Workers Pattern (Anti-Waste Design)
1. Use your **strongest model** strictly to write specs, immutable `pytest` proof files, and final diff audits.
2. Run **2-minute polling, retries, AST syntax/leak checks, and `pytest` execution inside plain local Python (`0` LLM tokens)** — never wake an expensive LLM just to poll status!
3. Grade every free worker like an employee (`valid_output_rate`, `truncation_rate`, `verified_high_signal_rate`) and automatically `PROMOTE`, `REPROMPT` (inline full context instead of truncated snippets), or `PAUSE` low-ROI loops.
4. For headless `omp -p` calls on Windows, pass closed piped stdin + `--no-tools --tools read,write` to skip unreachable MCP servers and prevent stdin-EOF hangs.
