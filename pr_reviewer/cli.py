
"""Command-line interface for the PR reviewer."""
import argparse
from pathlib import Path

from .reviewer import build_report, write_report
from .ast_analyzer import scan_directory


def main():
    """Run the documentation scanner or Git pull request reviewer."""
    parser = argparse.ArgumentParser(
        description="Automated Code Documentation & PR Reviewer"
    )

    parser.add_argument("--repo", default=".")
    parser.add_argument("--base", default="HEAD~1")
    parser.add_argument("--output", default="PR_REVIEW.md")
    parser.add_argument("--scan-only", action="store_true")

    args = parser.parse_args()
    repo = Path(args.repo).resolve()

    if not repo.is_dir():
        parser.error(f"Directory not found: {repo}")

    if args.scan_only:
        analyses = scan_directory(repo)

        for item in analyses:
            print(f"\nFILE: {item['file']}")

            for fn in item["functions"]:
                status = (
                    "documented"
                    if fn["docstring"]
                    else "MISSING DOCSTRING"
                )
                print(f"  {fn['name']} (line {fn['line']}): {status}")

        return

    try:
        report = build_report(repo, args.base)
        target = write_report(repo, report, args.output)
        print(f"Review saved: {target}")

    except RuntimeError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
