"""One projection with explicit dependency direction and stable generated IDs."""

from .codec import canonical, digest
from .study import evaluate as compare


def edge(source, target, relation):
    return {"source": source, "target": target, "relation": relation}


def build(c):
    nodes = [n.model_dump(mode="json") for n in c.nodes]
    edges = [x.model_dump(mode="json") for x in c.links]
    nodes.extend({**s.model_dump(mode="json"), "kind": "source"} for s in c.sources)
    for n in c.nodes:
        edges.extend(edge(s, n.id, "supports") for s in n.source_refs)
        edges.extend(edge(r, n.id, "realized_by") for r in n.requirement_refs)
        edges.extend(edge(n.id, v, "verified_by") for v in n.verification_refs)
        edges.extend(edge(s, n.id, "constrains") for s in (*n.substrate_refs, *n.constraint_refs, *n.guard_refs))
        p = {v.name: v.value for v in n.properties}
        edges.extend(edge(p[k], n.id, "requires") for k in ("actor", "object", "source_mode") if k in p)
        if "target_mode" in p:
            edges.append(edge(n.id, p["target_mode"], "transitions_to"))
    study = c.trade_study
    nodes.append({**compare(c), "kind": "trade_study", "label": study.question})
    for group, kind in ((study.candidates, "candidate"), (study.criteria, "criterion")):
        for item in group:
            nodes.append({**item.model_dump(mode="json"), "kind": kind})
            edges.append(edge(item.id, study.id, "supports"))
    edges.extend(edge(s, study.id, "supports") for s in study.source_refs)
    for record in c.evidence:
        nodes.append({**record.model_dump(mode="json"), "kind": "evidence", "label": record.id})
        edges.append(edge(record.verification_id, record.id, "recorded_as"))
    for gate in c.gates:
        nodes.append({**gate.model_dump(mode="json"), "kind": "gate", "label": gate.expected})
        edges.extend(edge(v, gate.id, "settles") for v in gate.verification_refs)
    unique = {canonical((e["source"], e["target"], e["relation"])): e for e in edges}
    return {"baseline_digest": digest(canonical(c.model_dump(mode="json"))), "nodes": nodes,
            "edges": [unique[k] for k in sorted(unique)], "direction": "upstream_to_consumer"}
