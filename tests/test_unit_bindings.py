from conftest import load
from test_unit_evidence import record

from hmt_requirements.engine import evaluate
from hmt_requirements.graph import build


def test_model_and_verification_bindings(raw):
    model = next(n for n in raw["nodes"] if n["id"] == "L_graph")
    model.update(substrate_refs=[], constraint_refs=[], verification_refs=[])
    transition = next(n for n in raw["nodes"] if n["id"] == "T_recover")
    transition["guard_refs"] = []
    codes = {f["code"] for f in evaluate(load(raw))["findings"]}
    assert {"SUBSTRATE_BINDING_MISSING", "CONSTRAINT_BINDING_MISSING", "VERIFICATION_MISSING",
            "GUARD_DECLARATION_MISMATCH"} <= codes


def test_evidence_in_canonical_graph(raw):
    raw["evidence"] = [record()]
    graph = build(load(raw))
    assert any(n["id"] == "OBS_one" and n["kind"] == "evidence" for n in graph["nodes"])
    assert {"source": "V_accept", "target": "OBS_one", "relation": "recorded_as"} in graph["edges"]
