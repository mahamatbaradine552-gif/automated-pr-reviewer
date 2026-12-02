"""PR review report generation."""
from __future__ import annotations
from pathlib import Path
from .git_analyzer import get_diff, get_changed_files, parse_diff_hunks
from .ast_analyzer import scan_directory
from .edge_cases import suggest_edge_cases

def build_report(repo: Path, base: str = "HEAD~1") -> str:
    diff = get_diff(repo, base)
    changed = get_changed_files(repo, base)
    hunks = parse_diff_hunks(diff)
    analyses = scan_directory(repo)
    changed_paths = {item.path for item in changed}

    lines = [
        "# Automated Pull Request Review",
        "",
        f"**Repository:** `{repo}`  ",
        f"**Comparison base:** `{base}`",
        "",
        "## 1. Pull request summary",
        "",
        f"- Files changed: **{len(changed)}**",
        f"- Lines added: **{sum(x.added for x in changed)}**",
        f"- Lines deleted: **{sum(x.deleted for x in changed)}**",
    ]
    if changed:
        lines += ["", "| File | Added | Deleted |", "|---|---:|---:|"]
        for item in changed:
            lines.append(f"| `{item.path}` | {item.added} | {item.deleted} |")
    else:
        lines.append("- No differences found for this comparison.")

    lines += ["", "## 2. Change overview", ""]
    if hunks:
        for item in hunks:
            lines.append(f"### `{item['path']}`")
            additions = [x.strip() for x in item["added_lines"] if x.strip()]
            deletions = [x.strip() for x in item["deleted_lines"] if x.strip()]
            lines.append(f"- Added non-empty lines: {len(additions)}")
            lines.append(f"- Removed non-empty lines: {len(deletions)}")
            for value in additions[:8]:
                lines.append(f"  - Added: `{value[:160]}`")
    else:
        lines.append("No textual diff hunks were found.")

    lines += ["", "## 3. Documentation review", ""]
    found = False
    for analysis in analyses:
        file_path = Path(analysis["file"])
        try:
            relative = file_path.relative_to(repo).as_posix()
        except ValueError:
            relative = file_path.as_posix()
        if changed_paths and relative not in changed_paths and file_path.name not in changed_paths:
            continue
        if "error" in analysis:
            lines.append(f"- Could not parse `{relative}`: {analysis['error']}")
            continue
        for fn in analysis["functions"]:
            if not fn["docstring"]:
                found = True
                lines.append(f"### Missing docstring: `{relative}:{fn['line']} – {fn['name']}()`")
                lines.append("Suggested starter:")
                lines.append("```python")
                lines.append(fn["suggested_docstring"])
                lines.append("```")
    if not found:
        lines.append("No missing function docstrings detected in the scanned changed files.")

    lines += ["", "## 4. Edge-case test recommendations", ""]
    test_found = False
    for analysis in analyses:
        file_path = Path(analysis["file"])
        try:
            relative = file_path.relative_to(repo).as_posix()
        except ValueError:
            relative = file_path.as_posix()
        if changed_paths and relative not in changed_paths and file_path.name not in changed_paths:
            continue
        if "error" in analysis:
            continue
        try:
            source_lines = file_path.read_text(encoding="utf-8").splitlines()
        except OSError:
            source_lines = []
        for fn in analysis["functions"]:
            test_found = True
            lines.append(f"### `{fn['name']}()` ({relative}:{fn['line']})")
            # Restrict heuristics to this function, not unrelated functions in the file.
            function_source = "\n".join(source_lines[fn["line"] - 1:fn["end_line"]])
            for suggestion in suggest_edge_cases(fn, function_source):
                lines.append(f"- {suggestion}")
    if not test_found:
        lines.append("No Python functions were available for edge-case analysis.")

    lines += [
        "",
        "## 5. Reviewer notes",
        "",
        "- This report uses static analysis and heuristics; it does not prove correctness.",
        "- Review suggested docstrings for accuracy before inserting them.",
        "- Run the project's test suite and add tests for the recommended edge cases.",
        "",
    ]
    return "\n".join(lines)

def write_report(repo: Path, report: str, output: str = "PR_REVIEW.md") -> Path:
    target = repo / output
    target.write_text(report, encoding="utf-8")
    return target
