"""Heuristic edge-case test recommendations."""
import ast

def suggest_edge_cases(function_info: dict, source: str = "") -> list[str]:
    """Suggest tests based on function signature and common risky operations."""
    suggestions = []
    name = function_info.get("name", "function")
    args = [a.lstrip("*") for a in function_info.get("args", [])]
    lowered = source.lower()

    if args:
        suggestions.append("Test required arguments with missing, None, and unexpected values where applicable.")
    if any(word in lowered for word in (" / ", "//", "%")):
        suggestions.append("Test zero as a divisor and values near zero to prevent division/modulo errors.")
    if any(word in lowered for word in ("[", ".index(", ".pop(")):
        suggestions.append("Test empty collections, one-item collections, and out-of-range indexes.")
    if any(word in lowered for word in ("open(", "read_text(", "write_text(")):
        suggestions.append("Test missing files, permission errors, and invalid file contents.")
    if any(word in lowered for word in ("int(", "float(", "json.loads", "datetime.strptime")):
        suggestions.append("Test malformed input and values with invalid formats or types.")
    if any(word in lowered for word in ("<", ">", "<=", ">=")):
        suggestions.append("Test boundary values immediately below, equal to, and above each threshold.")
    if "for " in lowered or "while " in lowered:
        suggestions.append("Test empty input, a single element, and a large input to check loop behavior.")
    if not suggestions:
        suggestions.append("Test the normal case, empty input, invalid input, and boundary values.")
    # Keep deterministic, avoid duplicate advice.
    return list(dict.fromkeys(suggestions))
