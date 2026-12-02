"""Command-line interface."""
import argparse
from pathlib import Path
from .reviewer import build_report, write_report
from .ast_analyzer import scan_directory

def main():
    parser = argparse.ArgumentParser(
        description="Generate docstring suggestions and an automated Git PR review."
    )
    parser.add_argument("--repo", default=".", help="Path to Git repository")
    parser.add_argument("--base", default="HEAD~1", help="Git comparison base, e.g. main or HEAD~1")
    parser.add_argument("--output", default="PR_REVIEW.md", help="Markdown report output filename")
    parser.add_argument("--scan-only", action="store_true", help="Scan Python AST without Git diff")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        parser.error(f"Repository directory does not exist: {repo}")

    if args.scan_only:
        analyses = scan_directory(repo)
        for item in analyses:
            print(f"\nFILE: {item['file']}")
            if "error" in item:
                print("  ERROR:", item["error"])
            for fn in item["functions"]:
                status = "documented" if fn["docstring"] else "MISSING DOCSTRING"
                print(f"  {fn['name']} (line {fn['line']}): {status}")
        return

    try:
        report = build_report(repo, args.base)
        target = write_report(repo, report, args.output)
    except RuntimeError as exc:
        parser.error(str(exc))
    print(f"Review complete. Report saved to: {target}")

if __name__ == "__main__":
    main()
