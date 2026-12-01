"""Bounded reachability over declared relationships; no causal proof or writes."""

from .graph import build


def traverse(graph, roots):
    paths = {r: [r] for r in roots}
    pending = sorted(roots)
    while pending:
        node = pending.pop(0)
        for e in graph["edges"]:
            if e["source"] == node and e["target"] not in paths:
                paths[e["target"]] = paths[node] + [e["target"]]
                pending.append(e["target"])
    return {key: paths[key] for key in sorted(paths)}


def analyze(c, proposal):
    graph = build(c)
    if proposal.baseline_digest != graph["baseline_digest"]:
        raise ValueError("STALE_BASELINE")
    roots = [x.node_id for x in proposal.changes]
    known = {n["id"] for n in graph["nodes"]}
    if len(set(roots)) != len(roots) or set(roots) - known:
        raise ValueError("UNKNOWN_OR_DUPLICATE_CHANGE")
    paths = traverse(graph, roots)
    verification = sorted(n.id for n in c.nodes if n.kind == "verification" and n.id in paths)
    return {"baseline_digest": graph["baseline_digest"], "hypothetical": True, "baseline_modified": False,
            "changes": [x.model_dump(mode="json") for x in proposal.changes], "paths": paths,
            "affected_ids": sorted(paths), "verification_ids": verification,
            "limitation": "Declared dependency impact only; no effects executed or causal proof."}
