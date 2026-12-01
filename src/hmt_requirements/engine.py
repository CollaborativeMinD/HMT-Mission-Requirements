"""Plan completeness and submitted observations have separate outcomes."""

from . import evidence, policy, study
from .graph import build


def evaluate(c):
    findings = policy.inspect(c)
    source_checks = evidence.sources(c)
    for s in source_checks:
        for code in s["codes"]:
            findings.append({"code": code, "node_id": s["id"], "policy_id": "RE-010",
                             "detail": "Supplied source integrity or quotation is incomplete."})
    comparison = study.evaluate(c)
    if comparison["supported_cells"] != len(comparison["cells"]):
        findings.append(policy.gap("TRADE_EVIDENCE_INCOMPLETE", "RE-010", "Retain and resolve missing support."))
    return {"schema_version": "1.0", "project_id": c.project_id,
            "plan_status": "STRUCTURALLY_COMPLETE" if not findings else "GAPS",
            "findings": findings, "sources": source_checks, "observations": evidence.observations(c),
            "trade_study": comparison, "graph": build(c), "contract": c.model_dump(mode="json"),
            "admission_authorized": False, "security_certification": False,
            "limitations": [*c.limitations, "Prose truth, model adequacy, authority and producer identity require external review."]}
