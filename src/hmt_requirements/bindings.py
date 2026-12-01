"""Require explicit verification, substrate and constraint relationships."""

from .checks import finding
from .vocabulary import properties


def inspect(node):
    if node.state != "declared":
        return []
    out = []
    if node.kind in {"quality", "dependency", "transition", "guard", "model", "interface"} and not node.verification_refs:
        out.append(finding("VERIFICATION_MISSING", node, "Applicable behavior needs a verification link."))
    if node.kind == "model" and not node.substrate_refs:
        out.append(finding("SUBSTRATE_BINDING_MISSING", node, "Bind the model to its characterized substrate."))
    if node.kind in {"model", "design"} and not node.constraint_refs:
        out.append(finding("CONSTRAINT_BINDING_MISSING", node, "Bind the composition or model to its limits."))
    if node.kind == "transition":
        declared = set(properties(node).get("guards", "").split(","))
        if not node.guard_refs or declared != set(node.guard_refs):
            out.append(finding("GUARD_DECLARATION_MISMATCH", node, "guards must list the exact comma-separated guard_refs."))
    return out
