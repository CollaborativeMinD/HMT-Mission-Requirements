"""An explicit synthetic design example; no fabricated execution receipts."""

from .codec import digest
from .example_nodes import core, inventory
from .vocabulary import POLICIES, ROLES


def example_study():
    candidates = [{"id": "C_" + role, "label": label, "disposition": "RETAINED",
                   "rationale": "Declared delivery option for this synthetic example.", "risks": ["Unqualified integration"]}
                  for role, label in zip(ROLES, ("MCP", "CLI", "Offline report", "Retained JSON"))]
    criteria = [{"id": "K_trace", "label": "Traceability", "acceptance": "Preserve stable IDs"},
                {"id": "K_local", "label": "Local review", "acceptance": "No target access"}]
    return {"id": "ST_delivery", "question": "How should this planning snapshot be delivered?",
            "comparison_group": "Local review of a synthetic requirements plan", "candidates": candidates,
            "criteria": criteria, "source_refs": ["S_design"],
            "cells": [{"candidate_id": c["id"], "criterion_id": k["id"], "status": "SUPPORTED",
                       "judgment": "The supplied design declares this intent; execution remains unverified.",
                       "source_refs": ["S_design"]} for c in candidates for k in criteria],
            "recommendations": [{"role": r, "candidate_id": "C_" + r, "rationale": "Declared fallback order."} for r in ROLES],
            "assumptions": ["Trusted human reviews semantic adequacy"],
            "validity_conditions": ["Synthetic planning scope only"], "change_triggers": ["Any real deployment"]}


def example():
    nodes = core() + inventory()
    source = "Synthetic design: MCP, CLI, offline report and retained JSON preserve stable IDs and need no target access."
    facets = []
    for i in range(1, 12):
        policy = f"RE-{i:03}"
        refs = [n["id"] for n in nodes if POLICIES[n["kind"]] == policy]
        if i == 8:
            refs = ["R_accept", "I_api"]
        if i == 10:
            refs = ["ST_delivery"]
        facets.append({"policy_id": policy, "node_refs": refs, "rationale": "Explicit synthetic plan treatment."})
    links = [{"source": "D_input", "target": "M_" + r, "relation": "governs", "rationale": "Declared mode"}
             for r in (*ROLES, "terminal")]
    links.extend([{"source": "G_digest", "target": "T_recover", "relation": "governs", "rationale": "Recovery guard"},
                  {"source": "D_input", "target": "T_recover", "relation": "governs", "rationale": "Dependency recovery"},
                  {"source": "I_api", "target": "V_accept", "relation": "verified_by", "rationale": "Ingress check"}])
    return {"project_id": "synthetic_receiver", "baseline": "design-v1", "environment": "local_example",
            "as_of": "2026-12-01T00:00:00Z", "scope": "Synthetic requirements planning demonstration",
            "authority": "Human operator retains acceptance", "definition_of_done": "Review all explicit policy facets",
            "task_plan": ["Inspect source", "Review graph", "Resolve gaps before implementing"],
            "gates": [{"id": "GATE_stale", "expected": "Stale requests fail without effects", "verification_refs": ["V_accept"]}],
            "exclusions": ["SysML interoperability", "Operational certification"],
            "limitations": ["This example has no execution evidence and proves no deployed behavior."],
            "nodes": nodes, "links": links, "facets": facets, "trade_study": example_study(),
            "sources": [{"id": "S_design", "label": "Synthetic design statement", "locator": "inline:example",
                         "content": source, "quote": source, "sha256": digest(source)}]}
