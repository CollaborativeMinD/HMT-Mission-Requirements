import inspect
import json
from pathlib import Path

from hmt_requirements import evidence, impact, study


def mutate(function, before, after):
    source = inspect.getsource(function)
    assert source.count(before) == 1
    namespace = function.__globals__.copy()
    exec(compile(source.replace(before, after), "<controlled-mutant>", "exec"), namespace)
    return namespace[function.__name__]


def test_four_guard_mutants(contract, raw):
    from conftest import load
    from test_unit_impact import proposal
    receipts = []
    stale = mutate(impact.analyze, 'proposal.baseline_digest != graph["baseline_digest"]', 'False')
    result = stale(contract, proposal(contract, baseline_digest="0" * 64))
    receipts.append({"mutant": "stale_guard_deleted", "expected": "ValueError: STALE_BASELINE",
                     "observed": "Accepted proposal", "killed": result["hypothetical"]})
    reverse = mutate(impact.traverse, 'e["source"] == node', 'e["target"] == node')
    result = reverse({"edges": [{"source": "A", "target": "B"}]}, ["A"])
    receipts.append({"mutant": "edge_direction_reversed", "expected": ["A", "B"],
                     "observed": list(result), "killed": list(result) != ["A", "B"]})
    bypass = mutate(evidence.sources, 'digest(s.content) != s.sha256', 'False')
    raw["sources"][0]["sha256"] = "0" * 64
    result = bypass(load(raw))
    receipts.append({"mutant": "hash_check_deleted", "expected": "UNVERIFIED",
                     "observed": result[0]["status"], "killed": result[0]["status"] != "UNVERIFIED"})
    drop = mutate(study.evaluate, 'for criterion in study.criteria:', 'for criterion in study.criteria[:1]:')
    result = drop(contract)
    receipts.append({"mutant": "matrix_column_deleted", "expected": 8,
                     "observed": len(result["cells"]), "killed": len(result["cells"]) != 8})
    Path("evidence/mutations.json").write_text(json.dumps(receipts, indent=2))
    assert all(r["killed"] for r in receipts)
