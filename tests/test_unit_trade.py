import copy

import pytest
from conftest import load

from hmt_requirements.engine import evaluate
from hmt_requirements.study import evaluate as study


@pytest.mark.parametrize("field,low,high", [("candidates", 4, 12), ("criteria", 1, 16), ("source_refs", 1, 32)])
def test_lower_bounds(raw, field, low, high):
    raw["trade_study"][field] = raw["trade_study"][field][:low - 1]
    with pytest.raises(ValueError):
        load(raw)


@pytest.mark.parametrize("field,count", [("candidates", 13), ("criteria", 17), ("source_refs", 33)])
def test_upper_bounds(raw, field, count):
    raw["trade_study"][field] = [raw["trade_study"][field][0]] * count
    with pytest.raises(ValueError):
        load(raw)


def test_full_matrix_and_rejected_preserved(raw):
    rejected = copy.deepcopy(raw["trade_study"]["candidates"][0])
    rejected.update(id="C_rejected", disposition="OUT_OF_SCOPE_RECC")
    raw["trade_study"]["candidates"].append(rejected)
    raw["trade_study"]["cells"] = []
    result = study(load(raw))
    assert len(result["cells"]) == 10
    assert all(c["status"] == "INSUFFICIENT_EVIDENCE" for c in result["cells"])
    assert result["candidates"][-1] == rejected
    assert [r["role"] for r in result["recommendations"]] == ["primary", "alternate", "contingency", "emergency"]


@pytest.mark.parametrize("case", ["order", "duplicate_cell", "unresolved", "rejected_role"])
def test_invalid_study(raw, case):
    s = raw["trade_study"]
    if case == "order":
        s["recommendations"].reverse()
    if case == "duplicate_cell":
        s["cells"].append(s["cells"][0])
    if case == "unresolved":
        s["cells"][0]["criterion_id"] = "nonexistent"
    if case == "rejected_role":
        s["candidates"][0]["disposition"] = "OUT_OF_SCOPE_RECC"
    with pytest.raises(ValueError):
        load(raw)


def test_missing_and_forged_sources(raw):
    raw["sources"][0]["sha256"] = "0" * 64
    result = evaluate(load(raw))
    assert result["plan_status"] == "GAPS"
    assert result["trade_study"]["supported_cells"] == 0
    assert result["sources"][0]["codes"] == ["SOURCE_HASH_MISMATCH"]
    raw["sources"][0].update(content=None, quote=None, sha256=None)
    assert evaluate(load(raw))["sources"][0]["codes"] == ["SOURCE_MISSING", "QUOTE_MISSING"]


def test_insufficient_declaration_stays_insufficient(raw):
    raw["trade_study"]["cells"][0]["status"] = "INSUFFICIENT_EVIDENCE"
    assert study(load(raw))["supported_cells"] == 7
