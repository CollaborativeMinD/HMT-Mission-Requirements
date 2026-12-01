"""Coverage of every policy subject, without broad applicability bypasses."""

from . import bindings
from .checks import check_node, check_transition, finding
from .vocabulary import ENTITIES, INTERFACES, POLICIES, QUALITIES, SUBSTRATES, properties

INVENTORY = (("quality", "category", QUALITIES, "RE-003"),
             ("entity", "category", ENTITIES, "RE-004"),
             ("substrate", "category", SUBSTRATES, "RE-005"),
             ("interface", "kind", INTERFACES, "RE-009"))


def gap(code, policy, detail):
    return {"code": code, "node_id": "POLICY_" + policy.replace("-", "_"),
            "policy_id": policy, "detail": detail}


def inventory(c):
    out = []
    for kind, key, required, policy in INVENTORY:
        present = {properties(n).get(key) for n in c.nodes if n.kind == kind}
        for category in sorted(required - present):
            out.append(gap("INVENTORY_MISSING", policy, category))
        for category in sorted(present - required, key=str):
            out.append(gap("INVENTORY_CATEGORY_INVALID", policy, str(category)))
    facets = {f.policy_id: f for f in c.facets}
    for i in range(1, 12):
        policy = f"RE-{i:03}"
        allowed = {n.id for n in c.nodes if POLICIES[n.kind] == policy}
        if policy == "RE-008":
            allowed = {n.id for n in c.nodes}
        if policy == "RE-010":
            allowed = {c.trade_study.id}
        if policy not in facets or not (set(facets[policy].node_refs) & allowed):
            out.append(gap("FACET_UNBOUND", policy, "Bind this policy to a relevant model element."))
    return out


def dependencies(c):
    out, nodes = [], {n.id: n for n in c.nodes}
    for n in c.nodes:
        if n.state != "declared":
            continue
        targets = {x.target for x in c.links if x.source == n.id}
        if n.kind == "dependency":
            modes = {properties(nodes[t]).get("name") for t in targets if nodes[t].kind == "mode"}
            if not {"primary", "alternate", "contingency", "emergency", "terminal"} <= modes:
                out.append(finding("PACE_T_INCOMPLETE", n, "Link all five modes to each dependency."))
            if not any(nodes[t].kind == "transition" for t in targets):
                out.append(finding("TRANSITION_BINDING_MISSING", n, "Bind dependency recovery to a transition."))
        if n.kind == "transition":
            out.extend(check_transition(n, nodes))
            guards = {x.source for x in c.links if x.target == n.id and nodes[x.source].kind == "guard"}
            if not guards:
                out.append(finding("GUARD_LINK_MISSING", n, "Connect a typed guard to the transition."))
    return out


def inspect(c):
    return inventory(c) + [f for n in c.nodes for f in check_node(n) + bindings.inspect(n)] + dependencies(c)
