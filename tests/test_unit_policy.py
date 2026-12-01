import pytest
from conftest import load, prop

from hmt_requirements.engine import evaluate
from hmt_requirements.policy import inspect


def codes(raw):
    return {f["code"] for f in inspect(load(raw))}


def test_complete_is_not_execution(contract):
    result = evaluate(contract)
    assert result["plan_status"] == "STRUCTURALLY_COMPLETE"
    assert result["observations"] == [{"verification_id": "V_accept", "status": "UNVERIFIED", "records": []}]
    assert not result["admission_authorized"] and not result["security_certification"]


@pytest.mark.parametrize("key", ["actor", "action", "object", "condition", "acceptance", "metric", "target", "unit", "basis"])
def test_requirement_omission(raw, key):
    prop(raw, "R_accept", key, None)
    assert "PROPERTY_MISSING" in codes(raw)


def test_unknown_sources_and_links(raw):
    node = raw["nodes"][0]
    node["state"] = "unknown"
    assert "UNKNOWN" in codes(raw)
    node["state"] = "declared"
    node["source_refs"] = []
    node["verification_refs"] = []
    raw["nodes"][2]["requirement_refs"] = []
    assert {"PROVENANCE_MISSING", "VERIFICATION_MISSING", "REQUIREMENT_LINK_MISSING"} <= codes(raw)


@pytest.mark.parametrize("node", ["Q_security", "E_environment", "B_capacity", "I_router"])
def test_inventory_gaps(raw, node):
    target = next(n for n in raw["nodes"] if n["id"] == node)
    target["properties"][0]["value"] = "invalid_category"
    assert {"INVENTORY_MISSING", "INVENTORY_CATEGORY_INVALID"} <= codes(raw)


def test_facets_and_modes(raw):
    raw["facets"] = []
    raw["links"] = []
    assert {"FACET_UNBOUND", "PACE_T_INCOMPLETE", "GUARD_LINK_MISSING"} <= codes(raw)


def test_equation_and_executed_claims(raw):
    prop(raw, "L_graph", "kind", "equation")
    prop(raw, "P_adapter", "claim_level", "executed")["verification_refs"] = []
    prop(raw, "V_accept", "claim_level", "made_up")
    assert {"LAW_PROVENANCE_MISSING", "EXECUTION_LINK_MISSING", "CLAIM_LEVEL_INVALID"} <= codes(raw)
    prop(raw, "L_graph", "formula_family", "discrete")
    prop(raw, "L_graph", "equation_id", "E1")
    assert "LAW_PROVENANCE_MISSING" not in codes(raw)


def test_terminal_restart_authority(raw):
    prop(raw, "T_recover", "source_mode", "M_terminal")
    assert "TERMINAL_RESTART_UNAUTHORIZED" in codes(raw)
    prop(raw, "T_recover", "restart_authority", "Independent operator restart approval")
    assert "TERMINAL_RESTART_UNAUTHORIZED" not in codes(raw)
    prop(raw, "T_recover", "source_mode", "G_digest")
    assert "MODE_REFERENCE_INVALID" in codes(raw)


def test_undeclared_transition(raw):
    prop(raw, "T_recover", "source_mode", None)
    assert "PROPERTY_MISSING" in codes(raw)
    raw["nodes"][6]["state"] = "unknown"
    assert "UNKNOWN" in codes(raw)
