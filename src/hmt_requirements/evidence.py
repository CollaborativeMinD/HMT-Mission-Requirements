"""Record consistency is not producer authentication or semantic truth."""

from .base import utc
from .codec import canonical, digest, parse
from .records import Witness
from .vocabulary import properties


def sources(contract):
    result = []
    for s in contract.sources:
        codes = []
        if not s.content or not s.sha256:
            codes.append("SOURCE_MISSING")
        elif digest(s.content) != s.sha256:
            codes.append("SOURCE_HASH_MISMATCH")
        if not s.quote or not s.content or s.quote not in s.content:
            codes.append("QUOTE_MISSING")
        result.append({"id": s.id, "status": "INTEGRITY_CHECKED" if not codes else "UNVERIFIED",
                       "codes": codes, "authenticity": "UNVERIFIED"})
    return result


def inspect_record(c, record, expected):
    codes = []
    age = (utc(c.as_of) - utc(record.captured_at)).total_seconds()
    if record.baseline != c.baseline or record.environment != c.environment:
        codes.append("CONTEXT_MISMATCH")
    if age < 0 or age > c.max_age_seconds:
        codes.append("STALE_OR_FUTURE")
    if digest(record.content) != record.sha256:
        codes.append("HASH_MISMATCH")
    actual = None
    try:
        witness = Witness.model_validate_json(canonical(parse(record.content)))
        actual = witness.actual
        if witness.verification_id != record.verification_id:
            codes.append("IDENTITY_MISMATCH")
        if witness.method != "executed":
            codes.append("NOT_EXECUTED")
        if actual != expected:
            codes.append("OBSERVATION_MISMATCH")
    except ValueError:
        codes.append("INVALID_WITNESS")
    return {"id": record.id, "verification_id": record.verification_id, "actual": actual,
            "codes": codes, "status": "RECORD_CONSISTENT" if not codes else "UNVERIFIED",
            "producer_authenticated": False}


def observations(c):
    checks = []
    for node in c.nodes:
        if node.kind != "verification":
            continue
        records = [e for e in c.evidence if e.verification_id == node.id]
        rows = [inspect_record(c, e, properties(node).get("expected")) for e in records]
        distinct = {r["actual"] for r in rows if r["actual"] is not None}
        status = "UNVERIFIED"
        if len(distinct) > 1:
            status = "CONTRADICTORY"
        elif rows and all(r["status"] == "RECORD_CONSISTENT" for r in rows):
            status = "RECORD_CONSISTENT"
        checks.append({"verification_id": node.id, "status": status, "records": rows})
    return checks
