"""Synthetic planning declarations, not operational evidence."""

from .vocabulary import ENTITIES, INTERFACES, QUALITIES, SUBSTRATES


def node(id_, kind, label, props, state="declared"):
    return {"id": id_, "kind": kind, "label": label, "state": state,
            "rationale": "Synthetic local receiver design; human review is required.",
            "properties": [{"name": k, "value": v} for k, v in props.items()],
            "source_refs": ["S_design"], "requirement_refs": [] if kind in {"requirement", "verification"} else ["R_accept"],
            "verification_refs": [] if kind == "verification" else ["V_accept"],
            "substrate_refs": ["B_topology"] if kind == "model" else [],
            "constraint_refs": ["C_size"] if kind in {"model", "design"} else [],
            "guard_refs": ["G_digest"] if kind == "transition" else []}


def core():
    return [
        node("R_accept", "requirement", "Reject stale input before admission", {
            "actor": "E_user_actuator", "action": "validate", "object": "E_service_effect",
            "condition": "Each submitted request", "acceptance": "Stale baseline returns STALE_BASELINE",
            "metric": "unauthorized effects", "target": "0", "unit": "count", "basis": "per rejected request"}),
        node("V_accept", "verification", "Stale input test", {"method": "integration",
            "procedure": "Submit wrong digest; check rejection and unchanged input.",
            "expected": "STALE_BASELINE; unchanged", "claim_level": "planned"}),
        node("O_review", "operation", "Review the returned plan", {"actor": "E_user_actuator",
            "action": "inspect", "object": "E_service_effect", "condition": "After evaluation",
            "result": "Human acceptance or recorded gaps"}),
        node("C_size", "constraint", "Input bound", {"metric": "canonical request size", "target": "1048576",
            "unit": "UTF-8 bytes", "basis": "per call, inclusive maximum"}),
        node("D_input", "dependency", "Valid supplied snapshot", {"guarantees": "Explicit context and identity",
            "resources": "Request payload", "authority": "Operator controls acceptance",
            "terminal_boundary": "No usable input: stop evaluation, no effects"}),
        node("G_digest", "guard", "Exact baseline match", {"predicate": "digest equals submitted digest",
            "comparison": "equal", "threshold": "exact", "unit": "SHA-256 hex", "basis": "per proposal",
            "history": "No historical state retained; caller supplies each snapshot"}),
        node("T_recover", "transition", "Recover evaluation", {"source_mode": "M_emergency",
            "target_mode": "M_primary", "authority": "Caller submits corrected snapshot",
            "guards": "G_digest", "recovery": "Validate the complete new request, without carrying old acceptance"}),
        node("L_graph", "model", "Finite dependency graph", {"kind": "discrete",
            "expression": "Directed reachability from changed nodes", "domain": "Declared graph only", "unit": "node count",
            "assumptions": "Edges represent declared dependencies; unmodeled edges remain unknown"}),
        node("P_adapter", "design", "Functional core and transport adapter", {"patterns": "Functional core; adapter",
            "behavior": "Validate a snapshot, return derived findings", "boundary": "No target I/O",
            "snippet": "result = evaluate(contract)", "claim_level": "illustrative"}),
    ]


def inventory():
    nodes = []
    for category in sorted(ENTITIES):
        nodes.append(node("E_" + category, "entity", category, {"category": category, "unit": "logical entity",
            "cardinality": "1..1", "distribution": "local demonstration", "authority": "Operator",
            "meaning": "A declared role within this synthetic design", "typing": "Logical entity"}))
    for category in sorted(QUALITIES):
        nodes.append(node("Q_" + category, "quality", category, {"category": category,
            "criterion": "No operational service is being qualified by this synthetic example",
            "condition": "Planning demonstration", "method": "Human applicability review"}, "not_applicable"))
    for category in sorted(SUBSTRATES):
        nodes.append(node("B_" + category, "substrate", category, {"category": category,
            "value": "Not measured", "unit": "unspecified", "uncertainty": "Not measured",
            "basis": "Synthetic model only"}, "not_applicable"))
    for category in sorted(INTERFACES):
        nodes.append(node("I_" + category, "interface", category, {"kind": category,
            "input": "Request snapshot", "output": "Assessment", "routing": "Explicit caller invocation",
            "rejection": "Invalid contract yields no assessment", "schema": "Request {contract: Contract}",
            "handoff": "Caller to local evaluator", "authority": "Caller supplies data; no effect authority",
            "cardinality": "One snapshot per request"}, "declared" if category == "api" else "not_applicable"))
    for mode in ("primary", "alternate", "contingency", "emergency", "terminal"):
        nodes.append(node("M_" + mode, "mode", mode, {"name": mode, "capability": "Inspect supplied declarations",
            "resources": "Caller-owned snapshot", "authority": "No authority granted by this mode",
            "preserved_requirements": "R_accept"}))
    return nodes
