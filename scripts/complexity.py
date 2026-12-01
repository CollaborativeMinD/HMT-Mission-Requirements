"""Exact physical module and AST function spans for Python and JavaScript."""

import ast

import esprima


def band(lines, function=False):
    thresholds = (45, 50, 60) if function else (100, 150, 180)
    return ("NOMINAL", "WATCH", "REFACTOR", "BLOCK")[sum(lines >= t for t in thresholds)]


def js_functions(value):
    result = []
    if isinstance(value, dict):
        if value.get("type") in {"FunctionDeclaration", "FunctionExpression", "ArrowFunctionExpression"}:
            result.append(value["loc"]["end"]["line"] - value["loc"]["start"]["line"] + 1)
        for item in value.values():
            result.extend(js_functions(item))
    elif isinstance(value, list):
        for item in value:
            result.extend(js_functions(item))
    return result


def measure(root):
    rows = []
    paths = sorted(p for folder in ("src", "scripts", "tests") for p in (root / folder).rglob("*")
                   if p.suffix in {".py", ".js", ".cjs"})
    for path in paths:
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".py":
            tree = ast.parse(text)
            spans = [n.end_lineno - n.lineno + 1 for n in ast.walk(tree)
                     if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))]
        else:
            spans = js_functions(esprima.parseScript(text, loc=True).toDict())
        lines = len(text.splitlines())
        rows.append({"path": path.relative_to(root).as_posix(), "lines": lines,
                     "band": band(lines), "functions": [{"lines": s, "band": band(s, True)} for s in spans]})
    return rows


def acceptable(rows):
    return all(r["band"] in {"NOMINAL", "WATCH"} and
               all(f["band"] in {"NOMINAL", "WATCH"} for f in r["functions"]) for r in rows)
