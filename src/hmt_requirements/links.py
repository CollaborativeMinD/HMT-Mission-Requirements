"""Resolve declared references without guessing omitted relationships."""

from .vocabulary import properties


def subset(values, allowed):
    if len(values) != len(set(values)) or set(values) - set(allowed):
        raise ValueError("duplicate or unresolved reference")


def validate_links(c):
    study = c.trade_study
    groups = (c.nodes, c.sources, c.evidence, c.gates, study.candidates, study.criteria)
    ids = [x.id for group in groups for x in group] + [study.id]
    if len(ids) != len(set(ids)) or any(x.startswith(("AUTO_", "POLICY_", "CELL_")) for x in ids):
        raise ValueError("IDs must be unique and outside reserved generated namespaces")
    nodes = {n.id: n for n in c.nodes}
    sources = {s.id for s in c.sources}
    for node in c.nodes:
        subset(node.source_refs, sources)
        subset(node.requirement_refs, {n.id for n in c.nodes if n.kind == "requirement"})
        subset(node.verification_refs, {n.id for n in c.nodes if n.kind == "verification"})
        for field, kind in (("substrate_refs", "substrate"), ("constraint_refs", "constraint"), ("guard_refs", "guard")):
            subset(getattr(node, field), {n.id for n in c.nodes if n.kind == kind})
        for key in ("actor", "object", "source_mode", "target_mode"):
            if key in properties(node):
                subset((properties(node)[key],), nodes)
    for link in c.links:
        subset((link.source, link.target), nodes)
    triples = [(x.source, x.target, x.relation) for x in c.links]
    if len(triples) != len(set(triples)):
        raise ValueError("duplicate link")
    subset(tuple(f.policy_id for f in c.facets), {f"RE-{n:03}" for n in range(1, 12)})
    for facet in c.facets:
        subset(facet.node_refs, {*nodes, study.id})
    for e in c.evidence:
        subset((e.verification_id,), {n.id for n in c.nodes if n.kind == "verification"})
    for gate in c.gates:
        subset(gate.verification_refs, {n.id for n in c.nodes if n.kind == "verification"})
    validate_study(study, sources)


def validate_study(study, sources):
    candidates = {x.id for x in study.candidates}
    criteria = {x.id for x in study.criteria}
    subset(study.source_refs, sources)
    for cell in study.cells:
        subset((cell.candidate_id,), candidates)
        subset((cell.criterion_id,), criteria)
        subset(cell.source_refs, study.source_refs)
    retained = {x.id for x in study.candidates if x.disposition == "RETAINED"}
    for role in study.recommendations:
        subset((role.candidate_id,), retained)
