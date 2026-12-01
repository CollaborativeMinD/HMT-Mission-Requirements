"""Assemble native receipts into a validated handoff without importing peer repositories."""
import argparse
import json
import shutil
from pathlib import Path

from jsonschema import validate
from runner_core import collect, digest_value, load_manifest, verify_stage, write_json


def resume(previous, out, stages, plan):
    checkpoint = json.loads((previous / "checkpoint.json").read_text(encoding="utf-8"))
    if (checkpoint["mission_id"] != plan["mission_id"]
            or checkpoint["baseline"] != plan["baseline"]
            or checkpoint["contract_sha256"] != digest_value({key: plan[key] for key in
                                                                ("environment", "requirements")})):
        raise ValueError("Resume baseline mismatch")
    prior = checkpoint["completed"]
    if [row["name"] for row in prior] != [row["name"] for row in stages[:len(prior)]]:
        raise ValueError("Resume stage order mismatch")
    if checkpoint["stage_specs"] != [digest_value(row) for row in stages[:len(prior)]]:
        raise ValueError("Resume stage plan changed")
    for row in prior:
        verify_stage(row, previous)
    if prior:
        shutil.copytree(previous / "stages", out / "stages")
    if (previous / "failure.json").is_file():
        shutil.copyfile(previous / "failure.json", out / "prior-failure.json")
    return prior


def handoff(plan, completed):
    links = []
    for row, stage in zip(completed, plan["stages"]):
        for requirement_id in stage["requirement_ids"]:
            links.append({"requirement_id": requirement_id, "stage": row["name"],
                          "effect_ref": row["artifact_ref"], "evidence_ref": row["evidence_ref"]})
    assurance = [row for row in completed if row["name"] == "mission_assurance"]
    rrca = [row for row in completed if row["name"] == "rrca"]
    return {"format": "hmt.mission-handoff.v1", "mission_id": plan["mission_id"],
            "baseline": plan["baseline"], "environment": plan["environment"],
            "requirements": plan["requirements"], "stages": completed, "trace_links": links,
            "decision": {"assurance_disposition": assurance[-1]["observed_effect"] if assurance else "NOT_RUN",
                         "rrca_state": rrca[-1]["observed_effect"] if rrca else "NOT_RUN",
                         "next_action": plan["next_action"]}}


def traverse(plan_path, out, execute=False, previous=None):
    plan = load_manifest(plan_path)
    if out.exists():
        raise FileExistsError(f"Choose a new output directory: {out}")
    if previous and out.is_relative_to(previous):
        raise ValueError("Resume output must be outside the prior run")
    out.mkdir(parents=True)
    completed = resume(previous, out, plan["stages"], plan) if previous else []
    base = plan_path.parent
    for index in range(len(completed), len(plan["stages"])):
        stage = plan["stages"][index]
        try:
            row = collect(stage, index + 1, base, out, execute)
            completed.append(row)
            write_json(out / "checkpoint.json", {"mission_id": plan["mission_id"],
                                                  "baseline": plan["baseline"],
                                                  "contract_sha256": digest_value({key: plan[key] for key in
                                                                                    ("environment", "requirements")}),
                                                  "stage_specs": [digest_value(s) for s in plan["stages"][:len(completed)]],
                                                  "completed": completed})
            next_name = plan["stages"][index + 1]["name"] if index + 1 < len(plan["stages"]) else None
            if row["status"] == "HOLD" and not (row["name"] == "mission_assurance" and next_name == "rrca"):
                raise ValueError(f"Stage {row['name']} is HOLD")
            if row["status"] == "GAPS" and not stage.get("continue_on_gaps", False):
                raise ValueError(f"Stage {row['name']} has gaps")
        except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
            write_json(out / "failure.json", {"stage": stage["name"], "index": index,
                                               "reason": str(error), "completed": len(completed)})
            return 2
    result = handoff(plan, completed)
    schema = Path(__file__).resolve().parents[2] / "docs/mission-handoff-v1.schema.json"
    validate(result, json.loads(schema.read_text(encoding="utf-8")))
    write_json(out / "handoff.json", result)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="Trusted operator-authored JSON plan")
    parser.add_argument("out", type=Path, help="New output directory")
    parser.add_argument("--execute", action="store_true", help="Run explicit argv commands in the trusted plan")
    parser.add_argument("--resume-from", type=Path, help="Prior checkpoint to verify and continue")
    args = parser.parse_args()
    try:
        code = traverse(args.plan.resolve(), args.out.resolve(), args.execute,
                        args.resume_from.resolve() if args.resume_from else None)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps({"status": "PASS" if code == 0 else "HOLD", "output": str(args.out)}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
