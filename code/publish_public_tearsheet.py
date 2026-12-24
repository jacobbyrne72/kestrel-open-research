#!/usr/bin/env python3
"""Zero-Leak Public Tear-Sheet & Salted SHA-256 Commitment Exporter for Kestrel.

Generates a clean, static, publish-ready research bundle (for a SEPARATE empty public repo
such as `kestrel-public-ledger` or Cloudflare Pages / Vercel) WITHOUT exposing:
  - strategy source code, entry/exit formulas, or feature weights
  - sub-minute timestamps (`HH:MM:SS`) or individual fill prices
  - API keys, `.env` values, emails, `0x...` wallet addresses, or broker/prop account IDs
  - raw `.parquet`, `.duckdb`, or `.jsonl` trade ledgers

HARD GOVERNANCE:
  - Read-only on Kestrel production artifacts; zero git pushes, zero uploads, $0.00 spend.
  - Strictly informational research documentation (no trade recommendations / solicitation).
  - Separates Historical Backtest (Net 2x Costs) vs Forward Paper/Shadow vs Verified Live Capital.
  - Fail-closed leak scanner aborts export if ANY secret/email/wallet/sub-minute timestamp leaks.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import pathlib
import re
import secrets
from datetime import datetime, timezone
from typing import Any, Dict, List

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = REPO_ROOT / "research" / "external_systems_screening" / "public_showcase_preview"

LIVE_ORDERS_AUTHORIZED: bool = False
NEW_SPEND_USD: float = 0.0

LEAK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("api_secret_prefix", re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{10,}|ghp_[A-Za-z0-9]{10,}|AIza[0-9A-Za-z_\-]{12,}|AKIA[0-9A-Z]{16})\b")),
    ("bearer_header", re.compile(r"Bearer\s+[A-Za-z0-9._\-+/=]{10,}", re.IGNORECASE)),
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")),
    ("evm_wallet", re.compile(r"\b0x[a-fA-F0-9]{40}\b")),
    ("sub_minute_ts", re.compile(r"\b\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?\b")),
    ("env_reference", re.compile(r"\.env\b|TOKEN_ROUTER_API_KEY|0XARCHIVE_API_KEY", re.IGNORECASE)),
)


def assert_no_leaks(text: str, label: str) -> None:
    """Fail-closed scanner rejecting any secret, PII, wallet, or sub-minute timestamp."""
    for name, pat in LEAK_PATTERNS:
        m = pat.search(text)
        if m:
            raise ValueError(f"LEAK_BLOCKED ({name}) in {label}: redacted match len={len(m.group(0))}")


def salted_commitment(payload: Dict[str, Any], salt_hex: str) -> str:
    """Commit to a hidden daily ledger using a private salt so low trade counts cannot be brute-forced."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(f"{salt_hex}:{canonical}".encode("utf-8")).hexdigest()


def collect_verified_public_summary() -> Dict[str, Any]:
    """Read ONLY aggregate non-identifying fields from verified local status JSONs."""
    sleeves: List[Dict[str, Any]] = []

    # 1. Sleeve-A Forward Shadow (date-only, aggregate realized %, zero timestamps/account IDs)
    g14_path = REPO_ROOT / "war_room" / "non_ohlcv_mining" / "g14_live_shadow_status.json"
    if g14_path.exists():
        g = json.loads(g14_path.read_text(encoding="utf-8"))
        sess = g.get("session") or {}
        bal = float(sess.get("day_start_balance") or 150_000.0)
        pnl_usd = float(sess.get("realized_pnl_usd") or 0.0)
        trade_date = str(sess.get("trade_date_et") or "")
        tca = g.get("tca_cusum") or {}
        sleeves.append({
            "sleeve_id": "Sleeve-A (US Equity Index Intraday Momentum)",
            "stage": "FORWARD_PAPER_SHADOW",
            "trade_date": trade_date,
            "net_daily_pct": round((pnl_usd / bal) * 100.0, 4) if bal > 0 else 0.0,
            "closed_trades": int(sess.get("closed_trades") or 0),
            "cost_model": "Live BBO + exchange micro fee (vs 1.50 bp 2x benchmark)",
            "live_is_bps": round(float(tca["mean_is_bps"]), 3) if tca.get("mean_is_bps") is not None else None,
            "commitment_inputs": {
                "date": trade_date,
                "sleeve": "Sleeve-A",
                "pnl_usd": round(pnl_usd, 2),
                "closed_trades": int(sess.get("closed_trades") or 0),
            },
        })

    # 2. Public-benchmark reference rows (aggregate facts verified 2026-12-23)
    return {
        "schema_version": "kestrel.public_tearsheet.v1",
        "generated_date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "live_capital_sleeves": 0,
        "research_notice": (
            "Informational quantitative engineering research only. Contains zero source code, "
            "zero sub-minute fills, zero trade recommendations, and zero capital solicitation. "
            "Historical backtests, forward paper shadows, and live capital are strictly separated."
        ),
        "sleeves": sleeves,
        "verified_public_qc_reference": [
            {"id": "#41", "label": "Liquidity Effect In Stocks", "cagr_5y": "-1.71%", "sharpe_5y": "-0.20", "max_dd_5y": "57.3%", "window": "True 5Y OOS (2016)"},
            {"id": "#381", "label": "ETF Mean Reversion", "cagr_5y": "-2.26%", "sharpe_5y": "-0.31", "max_dd_5y": "47.5%", "window": "True 5Y OOS (2019)"},
            {"id": "#246", "label": "SVXY/UVXY Switching", "cagr_5y": "15.47%", "sharpe_5y": "0.52", "max_dd_5y": "22.4%", "window": "True 5Y OOS (2018)"},
            {"id": "#72", "label": "Monthly Macro Factor Rotation", "cagr_5y": "21.06%", "sharpe_5y": "0.60", "max_dd_5y": "45.8%", "window": "IS pre-Sep 2024"},
            {"id": "#716", "label": "SMC Fibonacci", "cagr_5y": "29.22%", "sharpe_5y": "1.11", "max_dd_5y": "31.8%", "window": "IS pre-Aug 2026"},
            {"id": "#610", "label": "XAUUSD Squeeze ($0 fees)", "cagr_5y": "91.31%", "sharpe_5y": "1.68", "max_dd_5y": "42.3%", "window": "IS pre-Jun 2026"},
        ],
    }


def render_html(summary: Dict[str, Any], commitments: List[Dict[str, Any]]) -> str:
    rows_sleeves = "\n".join(
        f"<tr><td>{html.escape(s['sleeve_id'])}</td>"
        f"<td><span class='badge'>{html.escape(s['stage'])}</span></td>"
        f"<td>{html.escape(s['trade_date'])}</td>"
        f"<td>{s['net_daily_pct']:+.4f}%</td>"
        f"<td>{s['closed_trades']}</td>"
        f"<td>{s['live_is_bps'] if s['live_is_bps'] is not None else 'n/a'} bp</td>"
        f"<td><code>{html.escape(c['salted_sha256'][:16])}…</code></td></tr>"
        for s, c in zip(summary["sleeves"], commitments)
    ) or "<tr><td colspan='7'>No forward shadow records yet.</td></tr>"

    rows_qc = "\n".join(
        f"<tr><td>{html.escape(r['id'])}</td><td>{html.escape(r['label'])}</td>"
        f"<td>{html.escape(r['cagr_5y'])}</td><td>{html.escape(r['sharpe_5y'])}</td>"
        f"<td>{html.escape(r['max_dd_5y'])}</td><td>{html.escape(r['window'])}</td></tr>"
        for r in summary["verified_public_qc_reference"]
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Kestrel Quantitative Research — Public Aggregate Ledger</title>
<style>
  body{{font-family:system-ui,-apple-system,sans-serif;background:#0d1117;color:#e6edf3;max-width:980px;margin:2rem auto;padding:0 1.25rem;line-height:1.5}}
  h1,h2{{color:#f0f6fc}} .muted{{color:#8b949e;font-size:.9rem}}
  table{{width:100%;border-collapse:collapse;margin:1rem 0 2rem;font-size:.9rem}}
  th,td{{border:1px solid #30363d;padding:.55rem .7rem;text-align:left}}
  th{{background:#161b22}} .badge{{background:#1f6feb33;border:1px solid #1f6feb;padding:2px 8px;border-radius:12px;font-size:.78rem}}
  code{{background:#161b22;padding:2px 5px;border-radius:4px}}
</style>
</head>
<body>
<h1>Kestrel Quantitative Research — Public Aggregate Ledger</h1>
<p class="muted">Updated {html.escape(summary['generated_date_utc'])} &middot; Live capital sleeves: <strong>{summary['live_capital_sleeves']}</strong> &middot; {html.escape(summary['research_notice'])}</p>

<h2>Forward Paper / Shadow Commitments (Daily Aggregate Only, Salted SHA-256)</h2>
<table>
<thead><tr><th>Sleeve</th><th>Stage</th><th>Date</th><th>Net Daily %</th><th>Trades</th><th>Empirical IS</th><th>Ledger Hash</th></tr></thead>
<tbody>{rows_sleeves}</tbody>
</table>

<h2>Public Leaderboard Reality Reference (QuantConnect, Slippage Unstated)</h2>
<table>
<thead><tr><th>ID</th><th>Strategy</th><th>5Y CAGR</th><th>5Y Sharpe</th><th>5Y Max DD</th><th>OOS vs IS Window</th></tr></thead>
<tbody>{rows_qc}</tbody>
</table>
<p class="muted">Zero source code, zero entry formulas, zero sub-minute timestamps, and zero account/wallet identifiers are exported into this bundle.</p>
</body>
</html>
"""


def export_bundle(out_dir: pathlib.Path, salt_hex: str) -> Dict[str, Any]:
    summary = collect_verified_public_summary()
    commitments: List[Dict[str, Any]] = []
    for s in summary["sleeves"]:
        digest = salted_commitment(s["commitment_inputs"], salt_hex)
        commitments.append({
            "date": s["trade_date"],
            "sleeve_id": s["sleeve_id"],
            "stage": s["stage"],
            "net_daily_pct": s["net_daily_pct"],
            "salted_sha256": digest,
        })

    jsonl_text = "\n".join(json.dumps(c, sort_keys=True) for c in commitments) + "\n"
    html_text = render_html(summary, commitments)

    # Fail-closed leak verification before touching disk
    assert_no_leaks(jsonl_text, "daily_commitments.jsonl")
    assert_no_leaks(html_text, "index.html")

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "daily_commitments.jsonl").write_text(jsonl_text, encoding="utf-8")
    (out_dir / "index.html").write_text(html_text, encoding="utf-8")
    return {"out_dir": str(out_dir), "commitments": len(commitments), "bytes_html": len(html_text), "leaks": 0}


def main() -> int:
    parser = argparse.ArgumentParser(description="Export zero-leak Kestrel public aggregate tear-sheet preview.")
    parser.add_argument("--out-dir", type=pathlib.Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--preview", action="store_true", help="Write local preview only (no git push / deploy).")
    args = parser.parse_args()

    # Private salt stays in env/memory only — NEVER written to disk or stdout.
    salt_hex = os.environ.get("KESTREL_PUBLIC_COMMIT_SALT") or secrets.token_hex(32)
    res = export_bundle(args.out_dir, salt_hex)
    print(json.dumps({"ok": True, **res}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
