#!/usr/bin/env python3
"""
Cursor `stop` hook: commit and push documentation or significant app changes.

Only runs when the agent run status is `completed` (skips aborted/error).
Opt out: CURSOR_AUTO_PUSH=0 (or false/no).

Requires `origin` remote, `git` identity for commits, and network auth for push.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def run_git(repo: Path, *args: str, check: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        capture_output=True,
        check=check,
    )


def repo_has_origin(repo: Path) -> bool:
    p = run_git(repo, "remote", "get-url", "origin")
    return p.returncode == 0 and bool(p.stdout.strip())


def list_changed_paths(repo: Path) -> set[str]:
    paths: set[str] = set()
    for cmd in (
        ("diff", "--name-only"),
        ("diff", "--cached", "--name-only"),
        ("ls-files", "--others", "--exclude-standard"),
    ):
        p = run_git(repo, *cmd)
        if p.returncode != 0:
            continue
        for line in p.stdout.splitlines():
            line = line.strip()
            if line:
                paths.add(line.replace("\\", "/"))
    return paths


def is_doc_path(path: str) -> bool:
    p = path.replace("\\", "/").lower()
    if p.endswith(".md"):
        return True
    return p.startswith("docs/")


def is_significant_app(path: str) -> bool:
    p = path.replace("\\", "/")
    if p.startswith("src/"):
        return True
    if p.startswith("tests/"):
        return True
    if p.startswith(".github/"):
        return True
    if p.startswith(".cursor/hooks.json") or p.startswith(".cursor/hooks/"):
        return True
    name = Path(p).name
    if name in (
        "pyproject.toml",
        "package.json",
        "package-lock.json",
        "pnpm-lock.yaml",
        "yarn.lock",
        "Cargo.toml",
        "Makefile",
        "Dockerfile",
        ".gitignore",
        "LICENSE",
        "LICENSE.txt",
    ):
        return True
    return False


def should_handle(path: str) -> bool:
    if ".venv/" in path or path.startswith(".venv/"):
        return False
    if "__pycache__" in path:
        return False
    if path.startswith("dist/") or path.startswith("build/"):
        return False
    return is_doc_path(path) or is_significant_app(path)


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        payload = {}

    flag = os.environ.get("CURSOR_AUTO_PUSH", "1").strip().lower()
    if flag in ("0", "false", "no", "off"):
        print("[auto_push] CURSOR_AUTO_PUSH is disabled; skipping.", file=sys.stderr)
        return 0

    status = payload.get("status")
    if status in ("aborted", "error"):
        print(f"[auto_push] status={status!r}; skip push.", file=sys.stderr)
        return 0

    repo = Path.cwd().resolve()
    if not (repo / ".git").is_dir():
        print(f"[auto_push] Not a git repo: {repo}; skip.", file=sys.stderr)
        return 0

    if not repo_has_origin(repo):
        print(f"[auto_push] No origin remote in {repo}; skip.", file=sys.stderr)
        return 0

    changed = list_changed_paths(repo)
    to_stage = sorted(p for p in changed if should_handle(p))
    if not to_stage:
        print("[auto_push] No doc/significant-app changes among unstaged files; skip.", file=sys.stderr)
        return 0

    for path in to_stage:
        run_git(repo, "add", "--", path)

    st = run_git(repo, "diff", "--cached", "--quiet")
    if st.returncode == 0:
        print("[auto_push] Nothing staged after selective add; skip.", file=sys.stderr)
        return 0

    msg = "chore: sync docs and app (Cursor auto-push)"
    c = run_git(repo, "commit", "-m", msg)
    if c.returncode != 0:
        sys.stderr.write(c.stderr or c.stdout or "[auto_push] git commit failed\n")
        return 0

    p = run_git(repo, "push", "-u", "origin", "HEAD")
    if p.returncode != 0:
        sys.stderr.write(p.stderr or p.stdout or "[auto_push] git push failed\n")
        return 0

    print(f"[auto_push] Pushed: {msg}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    code = 0
    try:
        code = main()
    except Exception as exc:  # noqa: BLE001
        print(f"[auto_push] error: {exc}", file=sys.stderr)
        code = 0
    finally:
        emit({})
    raise SystemExit(code)
