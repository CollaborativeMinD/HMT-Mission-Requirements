import json

import pytest

from hmt_requirements.contract import Proposal
from hmt_requirements.graph import build
from hmt_requirements.impact import analyze, traverse


def proposal(contract, **changes):
    raw = {"baseline_digest": build(contract)["baseline_digest"],
           "changes": [{"node_id": "G_digest", "operation": "remove", "reason": "Adversarial deletion"}], **changes}
    return Proposal.model_validate_json(json.dumps(raw))


def test_causal_edge_intervention():
    edges = [{"source": a, "target": b} for a, b in [("A", "B"), ("B", "C"), ("C", "B"), ("Z", "A")]]
    assert traverse({"edges": edges}, ["A"]) == {"A": ["A"], "B": ["A", "B"], "C": ["A", "B", "C"]}
    assert traverse({"edges": edges[1:]}, ["A"]) == {"A": ["A"]}
    assert traverse({"edges": edges}, ["Z"])["C"] == ["Z", "A", "B", "C"]


def test_hypothetical_impact(contract):
    before = contract.model_dump_json()
    result = analyze(contract, proposal(contract))
    assert result["affected_ids"] == ["GATE_stale", "G_digest", "M_primary", "T_recover", "V_accept"]
    assert result["paths"]["M_primary"] == ["G_digest", "T_recover", "M_primary"]
    assert contract.model_dump_json() == before
    assert result["hypothetical"] and not result["baseline_modified"]


def test_stale_baseline(contract):
    with pytest.raises(ValueError, match="STALE_BASELINE"):
        analyze(contract, proposal(contract, baseline_digest="0" * 64))


@pytest.mark.parametrize("roots", [["missing"], ["G_digest", "G_digest"]])
def test_invalid_roots(contract, roots):
    changes = [{"node_id": r, "operation": "modify", "reason": "Test"} for r in roots]
    with pytest.raises(ValueError, match="UNKNOWN_OR_DUPLICATE"):
        analyze(contract, proposal(contract, changes=changes))
