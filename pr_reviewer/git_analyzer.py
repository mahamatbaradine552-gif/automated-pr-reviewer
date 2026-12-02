"""Git diff collection and parsing utilities."""
from __future__ import annotations
import subprocess
from dataclasses import dataclass
from pathlib import Path

@dataclass
class DiffFile:
    status: str
    path: str
    added: int = 0
    deleted: int = 0

def run_git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=repo, text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git command failed")
    return result.stdout

def get_diff(repo: Path, base: str = "HEAD~1") -> str:
    """Return unified diff between base and working tree/HEAD."""
    return run_git(repo, "diff", "--no-ext-diff", "--unified=3", base, "--")

def get_changed_files(repo: Path, base: str = "HEAD~1") -> list[DiffFile]:
    """Return changed files and line counts from git diff --numstat."""
    output = run_git(repo, "diff", "--numstat", base, "--")
    items = []
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        added, deleted, path = parts
        # Binary files use '-' for line counts.
        items.append(DiffFile(
            status="modified",
            path=path,
            added=int(added) if added.isdigit() else 0,
            deleted=int(deleted) if deleted.isdigit() else 0,
        ))
    return items

def parse_diff_hunks(diff_text: str) -> list[dict]:
    """Extract changed file names and added/deleted lines from unified diff."""
    files, current = [], None
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            current = {"path": line[6:], "added_lines": [], "deleted_lines": []}
            files.append(current)
        elif current is not None and line.startswith("+") and not line.startswith("+++"):
            current["added_lines"].append(line[1:])
        elif current is not None and line.startswith("-") and not line.startswith("---"):
            current["deleted_lines"].append(line[1:])
    return files
