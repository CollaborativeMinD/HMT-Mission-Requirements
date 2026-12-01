"""Offline projection: untrusted text stays data and never becomes executable code."""

import base64
import hashlib
from importlib.resources import files

from .codec import canonical
from .engine import evaluate


def markdown(result):
    lines = ["# Mission Requirements", "", result["contract"]["scope"], "",
             "Plan: " + result["plan_status"], "", "No admission authority or security certification.", "",
             "| Policy | Element | Gap |", "| --- | --- | --- |"]
    for f in result["findings"]:
        values = [str(f[k]).replace("|", "\\|").replace("\n", " ") for k in ("policy_id", "node_id", "code")]
        lines.append("| " + " | ".join(values) + " |")
    lines.extend(["", "Execution observations:", *["- " + o["verification_id"] + ": " + o["status"] for o in result["observations"]],
                  "", "The HTML and JSON retain all declarations, sources, alternatives and limitations."])
    return "\n".join(lines) + "\n"


def html(result):
    root = files("hmt_requirements").joinpath("data")
    script = "\n".join(root.joinpath("ui_" + name + ".js").read_text(encoding="utf-8")
                       for name in ("graph", "views", "impact", "main"))
    csp = "sha256-" + base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    payload = canonical(result).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = root.joinpath("report.html").read_text(encoding="utf-8")
    return template.replace("@@CSP@@", csp).replace("@@SCRIPT@@", script).replace("@@PAYLOAD@@", payload)


def report(c):
    result = evaluate(c)
    return {"assessment": result, "markdown": markdown(result), "html": html(result)}
