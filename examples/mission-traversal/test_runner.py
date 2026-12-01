"""Exercise fail-closed collection and checkpoint reconciliation with synthetic receipts."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from runner import traverse

NAMES = ("requirements", "architecture", "substrate", "governed_models", "mission_assurance")


def plan(root):
    requirement = {"id": "R_one", "statement": "Keep a bounded effect", "inputs": {"x": 1},
                   "expected_effect": "effect=1", "evidence_gate": "five local receipts",
                   "falsifier": "effect differs"}
    stages = []
    for index, name in enumerate(NAMES):
        native = "STABLE_AS_IS" if name == "mission_assurance" else "PASS"
        (root / f"{name}.json").write_text(json.dumps({"status": native, "effect": index}))
        stages.append({"name": name, "requirement_ids": ["R_one"],
                       "files": {"receipt": f"{name}.json"}, "artifact": "receipt",
                       "status": {"file": "receipt", "pointer": "/status", "map": {native: "PASS"}},
                       "effect": {"file": "receipt", "pointer": "/effect"},
                       "checks": [{"file": "receipt", "pointer": "/effect", "equals": index}],
                       "limitations": ["Synthetic fixture"]})
    return {"format": "hmt.mission-traversal-plan.v1", "mission_id": "synthetic",
            "baseline": "fixture-v1", "environment": "local", "next_action": "retain receipts",
            "requirements": [requirement], "stages": stages}


class RunnerTests(unittest.TestCase):
    def test_fault_resume_and_tamper(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            good = plan(root)
            bad = json.loads(json.dumps(good))
            bad["stages"][3]["checks"][0]["equals"] = 99
            bad_path, good_path = root / "bad.json", root / "good.json"
            bad_path.write_text(json.dumps(bad))
            good_path.write_text(json.dumps(good))
            failed = root / "failed"
            self.assertEqual(traverse(bad_path, failed), 2)
            self.assertEqual(json.loads((failed / "failure.json").read_text())["stage"], "governed_models")
            final = root / "final"
            self.assertEqual(traverse(good_path, final, previous=failed), 0)
            handoff = json.loads((final / "handoff.json").read_text())
            self.assertEqual([row["status"] for row in handoff["stages"]], ["PASS"] * 5)
            self.assertTrue((final / "prior-failure.json").is_file())
            changed = json.loads(json.dumps(good))
            changed["requirements"][0]["inputs"]["x"] = 2
            changed_path = root / "changed.json"
            changed_path.write_text(json.dumps(changed))
            with self.assertRaisesRegex(ValueError, "Resume baseline mismatch"):
                traverse(changed_path, root / "changed-resume", previous=failed)
            (failed / "stages/01-requirements/receipt.json").write_text("tampered")
            with self.assertRaisesRegex(ValueError, "Changed artifact"):
                traverse(good_path, root / "tampered-resume", previous=failed)

    def test_command_requires_explicit_execute(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            candidate = plan(root)
            candidate["stages"][0]["command"] = ["python", "-c", "print('operator command')"]
            path = root / "plan.json"
            path.write_text(json.dumps(candidate))
            self.assertEqual(traverse(path, root / "held"), 2)
            failure = json.loads((root / "held/failure.json").read_text())
            self.assertIn("requires --execute", failure["reason"])

    def test_explicit_command_records_exit_and_hashes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            candidate = plan(root)
            candidate["stages"][0]["command"] = [sys.executable, "-c", "print('native stage')"]
            path = root / "plan.json"
            path.write_text(json.dumps(candidate))
            self.assertEqual(traverse(path, root / "executed", execute=True), 0)
            record = json.loads((root / "executed/stages/01-requirements/evidence-index.json").read_text())
            self.assertEqual(record["command"]["exit_code"], 0)
            self.assertEqual(len(record["command"]["stdout_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
