import pytest
from conftest import load

from hmt_requirements.codec import canonical, digest
from hmt_requirements.evidence import observations


def record(**changes):
    body = canonical({"verification_id": "V_accept", "actual": "STALE_BASELINE; unchanged",
                      "method": "executed", "producer": "test harness", "run_id": "run1", "case_id": "stale"})
    return {"id": "OBS_one", "verification_id": "V_accept", "baseline": "design-v1",
            "environment": "local_example", "captured_at": "2026-12-01T00:00:00Z",
            "source_ref": "inline:test", "content": body, "sha256": digest(body), **changes}


def test_consistent_record_not_identity_proof(raw):
    raw["evidence"] = [record()]
    result = observations(load(raw))[0]
    assert result["status"] == "RECORD_CONSISTENT"
    assert not result["records"][0]["producer_authenticated"]


@pytest.mark.parametrize("change,code", [({"baseline": "other"}, "CONTEXT_MISMATCH"),
    ({"captured_at": "2026-11-29T00:00:00Z"}, "STALE_OR_FUTURE"),
    ({"captured_at": "2026-12-02T00:00:00Z"}, "STALE_OR_FUTURE"),
    ({"sha256": "0" * 64}, "HASH_MISMATCH"), ({"content": "garbage"}, "INVALID_WITNESS")])
def test_bad_records(raw, change, code):
    raw["evidence"] = [record(**change)]
    result = observations(load(raw))[0]
    assert result["status"] == "UNVERIFIED"
    assert code in result["records"][0]["codes"]


@pytest.mark.parametrize("key,value,code", [("method", "narrative", "NOT_EXECUTED"),
    ("actual", "effect committed", "OBSERVATION_MISMATCH"), ("verification_id", "Other", "IDENTITY_MISMATCH")])
def test_witness_claim_mismatch(raw, key, value, code):
    import json
    rec = record()
    body = json.loads(rec["content"])
    body[key] = value
    rec["content"] = canonical(body)
    rec["sha256"] = digest(rec["content"])
    raw["evidence"] = [rec]
    assert code in observations(load(raw))[0]["records"][0]["codes"]


def test_contradiction_and_age_boundary(raw):
    other = record(id="OBS_two")
    other["content"] = other["content"].replace("STALE_BASELINE; unchanged", "changed")
    other["sha256"] = digest(other["content"])
    raw["evidence"] = [record(), other]
    assert observations(load(raw))[0]["status"] == "CONTRADICTORY"
    raw["evidence"] = [record(captured_at="2026-11-30T00:00:00Z")]
    assert observations(load(raw))[0]["status"] == "RECORD_CONSISTENT"
