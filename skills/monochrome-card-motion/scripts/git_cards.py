#!/usr/bin/env python3
"""Turn a local Git repository into card-grid JSON.

The script reads local Git metadata only. It never pushes, commits, clones, or
changes the repository. The resulting JSON can be passed to build_grid.py.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ICON_BY_EXT = {
    ".py": "face", ".js": "wave", ".ts": "wave", ".tsx": "wave", ".jsx": "wave",
    ".ex": "globe", ".exs": "globe", ".rs": "stripes", ".go": "bars", ".java": "grid",
    ".rb": "ring", ".php": "pie", ".css": "checker", ".scss": "checker", ".html": "mesh",
    ".md": "checklist", ".json": "dots", ".yaml": "dots", ".yml": "dots", ".sql": "meter",
}


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args], check=False, capture_output=True, text=True)
    # rstrip only: "git status --porcelain" uses the first column, which may be a space.
    return proc.stdout.rstrip()


def remote_label(remote: str) -> str:
    if not remote:
        return "local"
    remote = remote.strip()
    if remote.startswith("git@") and ":" in remote:
        return remote.split(":", 1)[1].removesuffix(".git")
    parsed = urlparse(remote)
    if parsed.scheme and parsed.hostname:
        # Use hostname (never netloc) so "user:token@" credentials are dropped.
        host = parsed.hostname
        if parsed.port:
            host = f"{host}:{parsed.port}"
    else:
        host = parsed.netloc or parsed.path.split("/", 1)[0]
        if "@" in host:
            host = host.rsplit("@", 1)[1]
    path = parsed.path.strip("/").removesuffix(".git")
    return f"{host}/{path}" if path else host


def _status_path(line: str) -> str:
    """Extract the path from one 'git status --porcelain' line."""
    path = line[3:] if len(line) > 3 else ""
    if line[:1] in {"R", "C"} and " -> " in path:
        path = path.split(" -> ", 1)[1]
    path = path.strip()
    if len(path) >= 2 and path[0] == path[-1] == '"':
        path = path[1:-1]
    return path.rstrip("/")


def _distinct_paths(paths: list[str]) -> list[str]:
    unique: list[str] = []
    for path in paths:
        if path and path not in unique:
            unique.append(path)
    return unique


def modified_labels(paths: list[str], limit: int = 4) -> list[str]:
    """Build distinct card labels for modified paths.

    Several changed files can share a basename (for example pkg.zip in
    different folders). Identical paths are dropped, and when a basename is
    shared by different paths the parent folder is kept in the label so cards
    do not repeat the same text.
    """
    unique: list[str] = []
    for path in paths:
        if path and path not in unique:
            unique.append(path)
    names = Counter(Path(p).name or p for p in unique)
    labels: list[str] = []
    for path in unique:
        parts = Path(path).parts
        name = parts[-1] if parts else path
        label = name
        depth = 2
        while label in labels and depth <= len(parts):
            label = "/".join(parts[-depth:])
            depth += 1
        if names[name] > 1 and label == name and len(parts) > 1:
            label = "/".join(parts[-2:])
        if label in labels:
            continue
        labels.append(label)
        if len(labels) >= limit:
            break
    return labels


def compact(value: str, limit: int = 24) -> str:
    value = " ".join(value.replace("\n", " ").split())
    return value if len(value) <= limit else value[: limit - 1] + "…"


def plural(count: int | str, singular: str, plural_form: str | None = None) -> str:
    """Format a count with the correct singular or plural noun: 1 branch, 3 branches."""
    try:
        n = int(count)
    except (TypeError, ValueError):
        n = 0
    word = singular if abs(n) == 1 else (plural_form or singular + "s")
    return f"{count} {word}"


def repo_cards(repo: Path, seed: int = 21) -> dict[str, Any]:
    branch = git(repo, "branch", "--show-current") or "detached"
    remote = git(repo, "config", "--get", "remote.origin.url")
    head = git(repo, "log", "-1", "--format=%h|%s|%ad", "--date=short")
    head_hash, head_subject, head_date = (head.split("|", 2) + ["", "", ""])[:3]
    status_lines = git(repo, "status", "--porcelain").splitlines()
    commit_count = git(repo, "rev-list", "--count", "HEAD") or "0"
    files = [p for p in git(repo, "ls-files").splitlines() if p]
    branches = [b for b in git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines() if b]
    tags = [t for t in git(repo, "tag", "--list").splitlines() if t]
    contributors = [line for line in git(repo, "shortlog", "-sne", "HEAD").splitlines() if line]
    extensions = Counter(Path(f).suffix.lower() for f in files if Path(f).suffix)
    languages = [ext.lstrip(".") for ext, _ in extensions.most_common(3)]
    clean = not status_lines
    name = repo.name
    origin = remote_label(remote)
    top_language = ", ".join(languages) if languages else "mixed"
    status_label = "clean" if clean else plural(len(status_lines), "change")
    status_icon = "checklist" if clean else "loose"

    cards = [
        {"label": compact(name, 18), "meta": "repository", "icon": "grid", "dark": True},
        {"label": compact(branch, 18), "meta": "branch", "icon": "split"},
        {"label": compact(head_hash or "no commits", 18), "meta": compact(head_subject or "empty history", 22), "icon": "ring"},
        {"label": status_label, "meta": "worktree", "icon": status_icon},
        {"label": plural(commit_count, "commit"), "meta": "history", "icon": "bars"},
        {"label": plural(len(files), "file"), "meta": top_language, "icon": ICON_BY_EXT.get(extensions.most_common(1)[0][0], "dots") if extensions else "dots"},
        {"label": plural(len(contributors), "contributor"), "meta": "authors", "icon": "crew"},
        {"label": plural(len(branches), "branch", "branches"), "meta": "refs/heads", "icon": "tree"},
        {"label": plural(len(tags), "tag"), "meta": "release marks", "icon": "checker"},
        {"label": compact(origin, 20), "meta": "origin", "icon": "globe"},
        {"label": head_date or "unknown", "meta": "last update", "icon": "meter"},
        {"label": compact(top_language, 18), "meta": "top languages", "icon": "mesh"},
    ]
    # Add representative tracked files, recent commits, and worktree paths so the
    # default 5 x 6 layout remains informative instead of filling with placeholders.
    # Walk past repeated basenames so the four tracked-file cards stay distinct.
    for label in modified_labels(_distinct_paths(files), 4):
        suffix = Path(label).suffix.lower()
        cards.append({"label": compact(label, 18), "meta": "tracked file", "icon": ICON_BY_EXT.get(suffix, "dots")})
    recent_subjects = [line for line in git(repo, "log", "-5", "--format=%s").splitlines() if line]
    for subject in recent_subjects:
        cards.append({"label": compact(subject, 18), "meta": "recent commit", "icon": "ring"})
    dirty_paths = [_status_path(line) for line in status_lines if len(line) > 3]
    dirty_labels = modified_labels(dirty_paths, 4)
    if dirty_labels:
        for label in dirty_labels:
            cards.append({"label": compact(label, 18), "meta": "modified file", "icon": "loose", "dark": True})
    elif not status_lines:
        cards.append({"label": "No pending changes", "meta": "working tree", "icon": "checklist"})
    top_dirs = Counter(Path(f).parts[0] for f in files if Path(f).parts)
    for directory, count in top_dirs.most_common(5):
        cards.append({"label": compact(directory, 18), "meta": plural(count, "tracked file"), "icon": "tree"})
    # Keep the grid full without generic Card N labels when the repository is tiny.
    while len(cards) < 30:
        cards.append({"label": "Repository pulse", "meta": "Git dashboard", "icon": "meter"})
    return {
        "width": 1080,
        "height": 1440,
        "cols": 5,
        "rows": 6,
        "animate": True,
        "chrome": True,
        "seed": seed,
        "cards": cards,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a local Git repository into card-grid JSON")
    parser.add_argument("--repo", type=Path, required=True, help="Path to a local Git repository")
    parser.add_argument("--output", type=Path, default=Path("git-card-config.json"))
    parser.add_argument("--seed", type=int, default=21)
    args = parser.parse_args()
    repo = args.repo.expanduser().resolve()
    if not (repo / ".git").exists():
        raise SystemExit(f"Not a Git working tree: {repo}")
    config = repo_cards(repo, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output} from {repo}")
    print(f"Cards: {len(config['cards'])}, branch: {git(repo, 'branch', '--show-current') or 'detached'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
