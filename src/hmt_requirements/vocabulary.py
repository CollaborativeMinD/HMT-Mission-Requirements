"""Declared property vocabulary; missing facts are findings, unknown keys are invalid."""

PROPERTIES = {
    "requirement": ("actor", "action", "object", "condition", "acceptance", "metric", "target", "unit", "basis"),
    "operation": ("actor", "action", "object", "condition", "result"),
    "quality": ("category", "criterion", "condition", "method"),
    "entity": ("category", "unit", "cardinality", "distribution", "authority", "meaning", "typing"),
    "substrate": ("category", "value", "unit", "uncertainty", "basis"),
    "dependency": ("guarantees", "resources", "authority", "terminal_boundary"),
    "mode": ("name", "capability", "resources", "authority", "preserved_requirements"),
    "transition": ("source_mode", "target_mode", "authority", "guards", "recovery", "restart_authority"),
    "guard": ("predicate", "comparison", "threshold", "unit", "basis", "history"),
    "model": ("kind", "expression", "domain", "assumptions", "unit", "formula_family", "equation_id"),
    "interface": ("kind", "input", "output", "routing", "rejection", "schema", "handoff", "authority", "cardinality"),
    "design": ("patterns", "behavior", "boundary", "snippet", "claim_level"),
    "verification": ("method", "procedure", "expected", "claim_level"),
    "constraint": ("metric", "target", "unit", "basis"),
}
OPTIONAL = {"transition": {"restart_authority"}, "model": {"formula_family", "equation_id"}}
POLICIES = {"requirement": "RE-001", "operation": "RE-001", "constraint": "RE-002", "quality": "RE-003",
            "entity": "RE-004", "substrate": "RE-005", "dependency": "RE-006", "mode": "RE-006",
            "transition": "RE-006", "guard": "RE-006", "model": "RE-007", "interface": "RE-009",
            "design": "RE-011", "verification": "RE-001"}
QUALITIES = {"performance", "security", "availability", "consistency", "scalability", "reliability"}
ENTITIES = {"business_substrate", "review_feedback", "user_actuator", "service_effect", "environment"}
SUBSTRATES = {"capacity", "timing", "topology", "hardware_state", "uncertainty"}
INTERFACES = {"api", "webhook", "queue", "scheduler", "filter", "router", "switch"}
ROLES = ("primary", "alternate", "contingency", "emergency")


def properties(node):
    return {p.name: p.value for p in node.properties}
