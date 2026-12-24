#!/usr/bin/env python3
"""Standalone reference skeleton: Architect -> Free-Model Workers -> Deterministic Pytest Gate.

MIT-licensed educational template demonstrating how to run rotating $0/token OpenAI-compatible
coding workers inside isolated git worktrees behind AST hygiene, sealed-date, and immutable
pytest proof gates -- without polling workers inside paid LLM turns.

ZERO secrets, ZERO live trading logic, ZERO proprietary alpha.
Requires: Python 3.10+, git, pytest, httpx.
"""
from __future__ import annotations

import ast
import os
import pathlib
import re
import subprocess
import uuid
from dataclasses import dataclass
from typing import Sequence

import httpx

GATEWAY_URL = os.environ.get("FREE_SWARM_BASE_URL", "http://127.0.0.1:20128/v1")
GATEWAY_API_KEY = os.environ.get("FREE_SWARM_API_KEY", "local-router-placeholder")

# Rotate distinct model families across retries so one model cannot loop on its own bug.
DEFAULT_MODEL_ROTATION: tuple[str, ...] = (
    "model-family-a-free",
    "model-family-b-free",
    "model-family-c-free",
)

# Deterministic firewall blocking credentials or sealed future-date literals inside worker code.
FORBIDDEN_PATTERNS = re.compile(
    r"(os\.environ\[['\"](?:API_SECRET|PRIVATE_KEY|BROKER_PASSWORD)|\.env\b|SEALED_VAULT_DATE)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class WorkerTask:
    target_relpath: str
    proof_pytest_relpath: str
    spec_prompt: str
    max_attempts: int = 4


def extract_python_block(raw_text: str) -> str:
    match = re.search(r"```(?:python)?\s*\n(.*?)```", raw_text, re.DOTALL | re.IGNORECASE)
    return (match.group(1) if match else raw_text).strip()


def run_deterministic_gates(
    worktree: pathlib.Path,
    target_rel: str,
    proof_rel: str,
) -> tuple[bool, str]:
    """Run $0 syntax, security/seal hygiene, tamper-check, and immutable pytest gates."""
    target_file = worktree / target_rel
    if not target_file.exists():
        return False, f"Missing target file: {target_rel}"

    source = target_file.read_text(encoding="utf-8", errors="ignore")
    try:
        ast.parse(source)
    except SyntaxError as exc:
        return False, f"SyntaxError: {exc}"

    leak = FORBIDDEN_PATTERNS.search(source)
    if leak:
        return False, f"Firewall violation: forbidden token '{leak.group(0)}' in {target_rel}"

    dirty_tests = subprocess.run(
        ["git", "-C", str(worktree), "status", "--porcelain", "tests/"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    if dirty_tests:
        return False, "Tamper violation: worker modified files under tests/"

    proc = subprocess.run(
        ["pytest", "-q", "--tb=short", proof_rel],
        cwd=str(worktree),
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    if proc.returncode != 0:
        tail = (proc.stdout + "\n" + proc.stderr).strip()[-2500:]
        return False, f"Pytest proof failed:\n{tail}"

    return True, proc.stdout.strip()[-600:]


def execute_with_rotation(
    repo_root: pathlib.Path,
    task: WorkerTask,
    models: Sequence[str] = DEFAULT_MODEL_ROTATION,
) -> tuple[bool, str, str]:
    """Create an isolated git worktree, rotate free models until proof passes, return diff."""
    wt_root = repo_root / ".swarm_worktrees" / f"task-{uuid.uuid4().hex[:8]}"
    wt_root.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "-C", str(repo_root), "worktree", "add", "--detach", str(wt_root), "HEAD"],
        check=True,
    )

    last_error = ""
    try:
        for attempt in range(task.max_attempts):
            model = models[attempt % len(models)]
            user_prompt = (
                f"{task.spec_prompt}\n\n"
                f"Write complete Python code for `{task.target_relpath}` inside one python code block."
            )
            if last_error:
                user_prompt += f"\n\nPrevious attempt failed deterministic gates:\n{last_error}"

            with httpx.Client(timeout=120.0) as client:
                resp = client.post(
                    f"{GATEWAY_URL.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {GATEWAY_API_KEY}"},
                    json={
                        "model": model,
                        "messages": [
                            {
                                "role": "system",
                                "content": "Return only valid Python in a fenced block. Never touch tests/ or read secrets.",
                            },
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.1,
                        "max_tokens": 2048,
                    },
                )
            if resp.status_code != 200:
                last_error = f"HTTP {resp.status_code} from {model}"
                continue

            content = resp.json()["choices"][0]["message"]["content"]
            target_path = wt_root / task.target_relpath
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(extract_python_block(content) + "\n", encoding="utf-8")

            ok, msg = run_deterministic_gates(wt_root, task.target_relpath, task.proof_pytest_relpath)
            if ok:
                diff = subprocess.run(
                    ["git", "-C", str(wt_root), "diff", "--", task.target_relpath],
                    capture_output=True,
                    text=True,
                    check=False,
                ).stdout
                return True, model, diff or msg
            last_error = msg

        return False, "", last_error
    finally:
        subprocess.run(
            ["git", "-C", str(repo_root), "worktree", "remove", "--force", str(wt_root)],
            check=False,
        )
