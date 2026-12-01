"""Pre-build witness for graph impact and complete trade-study obligations."""

import hashlib
import itertools
import json
from datetime import datetime, timezone
from pathlib import Path

EDGES = [
    ("S_policy", "R_auth"), ("R_auth", "E_receiver"), ("R_auth", "M_recovery"),
    ("M_recovery", "G_epoch"), ("E_receiver", "I_commit"),
    ("G_epoch", "I_commit"), ("G_epoch", "V_stale"), ("I_commit", "V_valid"),
]


def downstream(edges, root):
    reached, pending = {root}, [root]
    while pending:
        node = pending.pop(0)
        for source, target in edges:
            if source == node and target not in reached:
                reached.add(target)
                pending.append(target)
    return sorted(reached)


def main():
    before = json.dumps(EDGES)
    candidates = ("A", "B", "C", "D")
    criteria = ("traceability", "offline")
    matrix = [{"candidate": c, "criterion": k, "status": "INSUFFICIENT_EVIDENCE"}
              for c, k in itertools.product(candidates, criteria)]
    actual = {"affected": downstream(EDGES, "R_auth"), "unchanged": before == json.dumps(EDGES),
              "ancestor_affected": "S_policy" in downstream(EDGES, "R_auth"),
              "matrix_size": len(matrix), "missing_support_retained": all(
                  row["status"] == "INSUFFICIENT_EVIDENCE" for row in matrix)}
    expected = {"affected": ["E_receiver", "G_epoch", "I_commit", "M_recovery", "R_auth", "V_stale", "V_valid"],
                "unchanged": True, "ancestor_affected": False, "matrix_size": 8,
                "missing_support_retained": True}
    assert actual == expected
    receipt = {"gate_id": "G-TRACER", "requirements": ["RE-008", "RE-010", "RE-012", "RRCA-TRACER-001"],
               "timestamp": datetime.now(timezone.utc).isoformat(), "expected": expected, "actual": actual,
               "method": "executed", "status": "PASS", "matrix": matrix,
               "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "scope": "Synthetic declared dependency graph; no causal or production claim",
               "falsifier": "A declared downstream node is omitted or the original graph is changed",
               "proceed_basis": "Expand strict contracts and report projections within TASK_PLAN.md"}
    folder = Path("evidence/tracer")
    folder.mkdir(parents=True, exist_ok=True)
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json"
    with (folder / name).open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2)
    print("G-TRACER PASS; immutable receipt: " + str(folder / name))


if __name__ == "__main__":
    main()
