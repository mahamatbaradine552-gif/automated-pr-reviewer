"""Python AST inspection and docstring suggestions."""
from __future__ import annotations
import ast
from pathlib import Path

def _argument_names(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    args = node.args
    positional = [a.arg for a in args.posonlyargs + args.args]
    if args.vararg:
        positional.append("*" + args.vararg.arg)
    positional.extend(a.arg for a in args.kwonlyargs)
    if args.kwarg:
        positional.append("**" + args.kwarg.arg)
    return positional

def analyze_python_file(path: Path) -> dict:
    """Return classes/functions and undocumented function information."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    functions, classes = [], []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Ignore nested methods here only if desired; ast.walk includes all.
            doc = ast.get_docstring(node)
            functions.append({
                "name": node.name,
                "line": node.lineno,
                "end_line": getattr(node, "end_lineno", node.lineno),
                "args": _argument_names(node),
                "returns": ast.unparse(node.returns) if node.returns else None,
                "docstring": doc,
                "is_async": isinstance(node, ast.AsyncFunctionDef),
                "suggested_docstring": build_docstring(node),
            })
        elif isinstance(node, ast.ClassDef):
            classes.append({
                "name": node.name,
                "line": node.lineno,
                "docstring": ast.get_docstring(node),
            })
    return {"file": str(path), "functions": functions, "classes": classes}

def build_docstring(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Create a useful NumPy/Google-style starter docstring from an AST node."""
    args = _argument_names(node)
    description = f"{node.name.replace('_', ' ').capitalize()}."
    lines = [description]
    if args:
        lines += ["", "Args:"]
        for arg in args:
            clean = arg.lstrip("*")
            if clean in {"self", "cls"}:
                continue
            lines.append(f"    {clean}: Description of {clean}.")
    if node.returns:
        lines += ["", "Returns:", f"    {ast.unparse(node.returns)}: Description of the returned value."]
    elif node.name.startswith(("get_", "find_", "calculate_", "compute_", "create_", "build_")):
        lines += ["", "Returns:", "    Result of the operation."]
    return '"""\n' + "\n".join(lines) + '\n"""'

def scan_directory(directory: Path) -> list[dict]:
    """Analyze all Python files below a directory, excluding common virtual env folders."""
    excluded = {".git", ".venv", "venv", "__pycache__", "site-packages"}
    results = []
    for path in directory.rglob("*.py"):
        if any(part in excluded for part in path.parts):
            continue
        try:
            results.append(analyze_python_file(path))
        except (SyntaxError, UnicodeDecodeError) as exc:
            results.append({"file": str(path), "error": str(exc), "functions": [], "classes": []})
    return results
