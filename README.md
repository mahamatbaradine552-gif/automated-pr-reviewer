# Automated Code Documentation & PR Reviewer

A Python command-line tool that:
- Reads Git diffs and summarizes changed files and line counts.
- Parses Python source code with the built-in `ast` module.
- Finds functions without docstrings and proposes Google-style starter docstrings.
- Recommends edge-case tests using static heuristics.
- Writes a Markdown review report.

## Requirements
- Python 3.10+
- Git installed and available on PATH
- A Git repository containing Python code

No third-party Python packages are required.

## Setup (Windows / VS Code)

1. Extract the ZIP file.
2. Open the extracted `automated_pr_reviewer` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

5. Install the project in editable mode:

```powershell
py -m pip install -e .
```

## Run against a Git repository

The tool compares the working tree and current HEAD against `HEAD~1` by default:

```powershell
pr-reviewer --repo "C:\path\to\your\repository" --base HEAD~1
```

Compare against a branch:

```powershell
pr-reviewer --repo "C:\path\to\your\repository" --base main
```

Choose a report name:

```powershell
pr-reviewer --repo "C:\path\to\your\repository" --base main --output review.md
```

The report is saved inside the repository as `PR_REVIEW.md`.

## Scan without Git

To list functions and docstring status in a directory:

```powershell
py -m pr_reviewer.cli --repo . --scan-only
```

## Run tests

From the project root:

```powershell
py -m unittest discover -s tests -v
```

## Example

Given this function:

```python
def calculate_average(numbers):
    return sum(numbers) / len(numbers)
```

The tool can suggest a starter docstring and tests such as:
- Empty list input.
- One-element list.
- Non-numeric values.
- Division-by-zero behavior (if the implementation divides by a computed zero).

## How it works

### Git diff analyzer
Uses `git diff --numstat` and unified diff output to identify changed files and summarize additions/deletions.

### AST parser
Uses Python's built-in Abstract Syntax Tree parser. It extracts function names, line numbers, arguments, return annotations, async status, classes, and existing docstrings.

### Documentation generator
Creates editable starter docstrings from function names, parameters, and return annotations. It does not invent detailed business logic descriptions.

### Edge-case reviewer
Uses lightweight source-code heuristics to recommend tests for division, indexing, file I/O, parsing, comparisons, and loops.

## Limitations and next improvements
- Current AST analysis supports Python files only.
- The reviewer is heuristic-based, not an AI proof of correctness.
- It does not automatically modify source files or commit changes.
- Test coverage detection is recommendation-based; it does not yet map every function to existing tests.
- A future version can integrate an LLM, GitHub pull request API, CI checks, and coverage reports.
