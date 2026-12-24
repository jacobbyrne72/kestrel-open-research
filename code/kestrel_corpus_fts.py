"""Local SQLite FTS5 index for Kestrel's readable corpus (books, receipts, handoffs).

Purpose:
  Give future agents sub-second lexical search over the on-disk corpus without
  re-reading gigabytes of raw text or stuffing whole PDFs into an LLM context.
  This is the zero-new-dependency bootstrap layer; upgrade to Tantivy/LanceDB/
  PageIndex as described in AGENT_HANDOFF/CORPUS_READING_INFRASTRUCTURE.md.

Usage (Kestrel venv python):
  python tools/corpus_ingest/kestrel_corpus_fts.py build
  python tools/corpus_ingest/kestrel_corpus_fts.py search "order flow imbalance" --limit 10
  python tools/corpus_ingest/kestrel_corpus_fts.py stats
"""
from __future__ import annotations

import argparse
import glob as globmod
import json
import os
import re
import sqlite3
from collections.abc import Iterable, Iterator, Sequence
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB = ROOT / "artifacts" / "library" / "kestrel_corpus_fts.sqlite"
BOOK_MD_ROOT = ROOT / "research" / "book_markdown"
LONGCAT_KB = ROOT / "artifacts" / "library" / "longcat_equations_kb.jsonl"

DEFAULT_MARKDOWN_GLOBS = (
    ("book_markdown", "research/book_markdown/**/*.md"),
    ("research_receipt", "war_room/non_ohlcv_mining/*.md"),
    ("agent_handoff", "AGENT_HANDOFF/*.md"),
    ("handoff_doc", "docs/*.md"),
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs(
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    path TEXT NOT NULL,
    title TEXT NOT NULL,
    chunk INTEGER NOT NULL,
    text TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
    source UNINDEXED,
    path UNINDEXED,
    title,
    text,
    tokenize='porter unicode61'
);
"""


def utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def clean_text(text: object) -> str:
    if text is None:
        return ""
    if not isinstance(text, str):
        try:
            text = json.dumps(text, ensure_ascii=False)
        except (TypeError, ValueError):
            text = str(text)
    return re.sub(r"\s+", " ", text.replace("\x00", "")).strip()


def chunk_markdown(text: str, max_chars: int = 1800) -> list[str]:
    """Chunk Markdown on paragraph-ish boundaries without cutting every line."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return []
    chunks: list[str] = []
    current: list[str] = []
    size = 0
    for para in re.split(r"\n{2,}", text):
        para = para.strip()
        if not para:
            continue
        if len(para) > max_chars:
            if current:
                chunks.append("\n\n".join(current))
                current, size = [], 0
            step = max_chars - 200
            for i in range(0, len(para), step):
                chunks.append(para[i : i + max_chars])
            continue
        if size + len(para) + 2 > max_chars and current:
            chunks.append("\n\n".join(current))
            current, size = [], 0
        current.append(para)
        size += len(para) + 2
    if current:
        chunks.append("\n\n".join(current))
    return [c.strip() for c in chunks if len(c.strip()) >= 80]


def _glob_paths(pattern: str) -> list[Path]:
    if any(ch in pattern for ch in "*?["):
        if Path(pattern).is_absolute():
            return sorted(Path(p) for p in globmod.glob(pattern, recursive=True))
        return sorted(ROOT.glob(pattern))
    p = Path(pattern) if Path(pattern).is_absolute() else ROOT / pattern
    return [p] if p.exists() else []


def iter_markdown_docs(source: str, paths: Iterable[Path]) -> Iterator[dict]:
    for p in paths:
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = p.resolve().relative_to(ROOT).as_posix() if p.resolve().is_relative_to(ROOT) else str(p)
        title = p.stem.replace("_", " ")[:180]
        for i, chunk in enumerate(chunk_markdown(text)):
            yield {"source": source, "path": rel, "title": title, "chunk": i, "text": chunk}


def iter_equation_docs(path: Path) -> Iterator[dict]:
    if not path.is_file():
        return
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            parsed = row.get("parsed") or {}
            if not isinstance(parsed, dict):
                continue
            title = clean_text(row.get("title") or "")
            author = clean_text(row.get("author") or "")
            book_id = row.get("logical_book_id") or ""
            page = row.get("page_range") or ""
            takeaway = clean_text(parsed.get("chapter_takeaway") or "")
            eqs = parsed.get("equations") or []
            if takeaway:
                text = f"{takeaway} [{book_id} {title} {author} {page}]"
                yield {
                    "source": "longcat_equations",
                    "path": f"artifacts/library/longcat_equations_kb.jsonl::{book_id}::{row.get('chunk_idx')}",
                    "title": f"{book_id} {title[:120]}".strip(),
                    "chunk": int(row.get("chunk_idx") or 0),
                    "text": text,
                }
            for ei, eq in enumerate(eqs if isinstance(eqs, list) else []):
                if not isinstance(eq, dict):
                    continue
                parts = [
                    clean_text(eq.get("name") or ""),
                    clean_text(eq.get("exact_formula") or ""),
                    clean_text(eq.get("variables") or ""),
                    clean_text(eq.get("kestrel_pillar") or ""),
                    clean_text(eq.get("target_assets") or ""),
                    clean_text(eq.get("holding_or_update_cadence") or ""),
                    clean_text(eq.get("graveyard_novelty") or ""),
                    clean_text(eq.get("actionable_kestrel_hook") or ""),
                ]
                body = " | ".join(x for x in parts if x)
                if not body:
                    continue
                ref = clean_text(eq.get("page_or_section_ref") or page)
                yield {
                    "source": "longcat_equations",
                    "path": f"artifacts/library/longcat_equations_kb.jsonl::{book_id}::{row.get('chunk_idx')}::{ei}",
                    "title": f"{book_id} {clean_text(eq.get('name') or title)[:120]}".strip(),
                    "chunk": ei,
                    "text": f"{body} [ref: {ref}] [{title}]",
                }


def build_index(
    db_path: Path = DEFAULT_DB,
    markdown_globs: Sequence[tuple[str, str]] = DEFAULT_MARKDOWN_GLOBS,
    equation_file: Path | None = LONGCAT_KB,
) -> dict:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = db_path.with_suffix(db_path.suffix + f".{os.getpid()}.tmp")
    if tmp.exists():
        tmp.unlink()
    conn = sqlite3.connect(str(tmp))
    try:
        conn.executescript(SCHEMA)
        n_docs = 0
        n_len = 0
        for source, pattern in markdown_globs:
            for doc in iter_markdown_docs(source, _glob_paths(pattern)):
                cur = conn.execute(
                    "INSERT INTO docs(source,path,title,chunk,text) VALUES(?,?,?,?,?)",
                    (doc["source"], doc["path"], doc["title"], doc["chunk"], doc["text"]),
                )
                conn.execute(
                    "INSERT INTO docs_fts(rowid,source,path,title,text) VALUES(?,?,?,?,?)",
                    (cur.lastrowid, doc["source"], doc["path"], doc["title"], doc["text"]),
                )
                n_docs += 1
                n_len += len(doc["text"])
        if equation_file is not None:
            for doc in iter_equation_docs(Path(equation_file)):
                cur = conn.execute(
                    "INSERT INTO docs(source,path,title,chunk,text) VALUES(?,?,?,?,?)",
                    (doc["source"], doc["path"], doc["title"], doc["chunk"], doc["text"]),
                )
                conn.execute(
                    "INSERT INTO docs_fts(rowid,source,path,title,text) VALUES(?,?,?,?,?)",
                    (cur.lastrowid, doc["source"], doc["path"], doc["title"], doc["text"]),
                )
                n_docs += 1
                n_len += len(doc["text"])
        conn.commit()
    finally:
        conn.close()
    os.replace(tmp, db_path)
    return {
        "db_path": str(db_path),
        "docs": n_docs,
        "chars": n_len,
        "built_utc": utc_now(),
    }


def connect(db_path: Path = DEFAULT_DB) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def fts_query(q: str, any_word: bool = False) -> str:
    terms = [t for t in re.findall(r"[A-Za-z0-9_]+", q or "") if t]
    if not terms:
        return ""
    quoted = [f'"{t}"' for t in terms]
    return (" OR " if any_word else " AND ").join(quoted)


def search(db_path: Path, query: str, limit: int = 10, any_word: bool = False) -> list[dict]:
    expr = fts_query(query, any_word=any_word)
    if not expr:
        return []
    with connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT d.source, d.path, d.title, d.chunk,
                   snippet(docs_fts, 3, '[', ']', ' ... ', 28) AS snippet,
                   bm25(docs_fts, 0.0, 0.0, 3.0, 1.0) AS score
            FROM docs_fts
            JOIN docs d ON d.id = docs_fts.rowid
            WHERE docs_fts MATCH ?
            ORDER BY score
            LIMIT ?
            """,
            (expr, int(limit)),
        ).fetchall()
    return [dict(r) for r in rows]


def stats(db_path: Path) -> dict:
    if not Path(db_path).exists():
        return {"db_path": str(db_path), "exists": False}
    with connect(db_path) as conn:
        total = conn.execute("SELECT COUNT(*) FROM docs").fetchone()[0]
        by_source = {
            r[0]: r[1]
            for r in conn.execute("SELECT source, COUNT(*) FROM docs GROUP BY source ORDER BY 2 DESC")
        }
        size = Path(db_path).stat().st_size
    return {"db_path": str(db_path), "exists": True, "docs": total, "bytes": size, "by_source": by_source}


def main() -> None:
    ap = argparse.ArgumentParser(description="Kestrel local corpus FTS5 index")
    sub = ap.add_subparsers(dest="cmd", required=True)
    bp = sub.add_parser("build", help="Build/rebuild the local corpus FTS index")
    bp.add_argument("--db", default=str(DEFAULT_DB))
    sp = sub.add_parser("search", help="Search the local corpus FTS index")
    sp.add_argument("query")
    sp.add_argument("--db", default=str(DEFAULT_DB))
    sp.add_argument("--limit", type=int, default=10)
    sp.add_argument("--any", action="store_true", help="OR terms instead of AND")
    sub.add_parser("stats", help="Show index stats").add_argument("--db", default=str(DEFAULT_DB))
    args = ap.parse_args()
    if args.cmd == "build":
        print(json.dumps(build_index(Path(args.db)), indent=2))
    elif args.cmd == "stats":
        print(json.dumps(stats(Path(args.db)), indent=2))
    else:
        rows = search(Path(args.db), args.query, args.limit, args.any)
        if not rows:
            print("no matches")
            return
        for r in rows:
            print(f"[{r['source']}] {r['path']} :: {r['title']} (chunk {r['chunk']}, score {r['score']:.2f})")
            print(f"  {r['snippet']}")


if __name__ == "__main__":
    main()
