"""Structural plan obligations; declarations still require human review."""

from .vocabulary import OPTIONAL, POLICIES, PROPERTIES, properties


def finding(code, node, detail, policy=None):
    return {"code": code, "node_id": node.id, "policy_id": policy or POLICIES[node.kind],
            "detail": detail}


def check_node(node):
    values, out = properties(node), []
    if node.state == "unknown":
        return [finding("UNKNOWN", node, node.rationale)]
    if node.state == "not_applicable":
        return []
    missing = set(PROPERTIES[node.kind]) - OPTIONAL.get(node.kind, set()) - values.keys()
    for name in sorted(missing):
        out.append(finding("PROPERTY_MISSING", node, name))
    if not node.source_refs:
        out.append(finding("PROVENANCE_MISSING", node, "Supply an anchored source."))
    if node.kind not in {"requirement", "verification"} and not node.requirement_refs:
        out.append(finding("REQUIREMENT_LINK_MISSING", node, "Link this element to its requirement."))
    if node.kind == "requirement" and not node.verification_refs:
        out.append(finding("VERIFICATION_MISSING", node, "Define an observable verification."))
    if node.kind == "model" and values.get("kind") == "equation":
        for name in ("formula_family", "equation_id"):
            if name not in values:
                out.append(finding("LAW_PROVENANCE_MISSING", node, name))
    if node.kind in {"design", "verification"}:
        if values.get("claim_level") not in {"illustrative", "planned", "executed"}:
            out.append(finding("CLAIM_LEVEL_INVALID", node, "Use illustrative, planned, or executed."))
        if node.kind == "design" and values.get("claim_level") == "executed" and not node.verification_refs:
            out.append(finding("EXECUTION_LINK_MISSING", node, "Executed snippets need verification links."))
    return out


def check_transition(node, nodes):
    values, out = properties(node), []
    for name in ("source_mode", "target_mode"):
        target = nodes.get(values.get(name))
        if target is not None and target.kind != "mode":
            out.append(finding("MODE_REFERENCE_INVALID", node, name))
    source = nodes.get(values.get("source_mode"))
    if source and properties(source).get("name") == "terminal" and not values.get("restart_authority"):
        out.append(finding("TERMINAL_RESTART_UNAUTHORIZED", node, "Declare separate restart authority."))
    return out
