"""Receipt collection for an optional, repository-independent mission traversal."""
import hashlib
import json
import re
import shutil
import subprocess

ORDER = ("requirements", "architecture", "substrate", "governed_models", "mission_assurance")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest_value(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def confined(base, relative):
    path = (base / relative).resolve()
    if not path.is_relative_to(base.resolve()):
        raise ValueError(f"Receipt path escapes run directory: {relative}")
    return path


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def pointer(value, expression):
    if expression == "":
        return value
    if not expression.startswith("/"):
        raise ValueError("Pointers must use RFC 6901 syntax")
    for token in expression[1:].split("/"):
        key = token.replace("~1", "/").replace("~0", "~")
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def load_manifest(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("format") != "hmt.mission-traversal-plan.v1":
        raise ValueError("Unsupported traversal plan")
    for key in ("mission_id", "baseline", "environment", "next_action"):
        if not isinstance(data.get(key), str) or not data[key]:
            raise ValueError(f"Missing {key}")
    requirements = data.get("requirements")
    if not isinstance(requirements, list) or not requirements:
        raise ValueError("Requirements are required")
    ids = [row["id"] for row in requirements]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate requirement ID")
    names = [stage["name"] for stage in data.get("stages", [])]
    if names[:5] != list(ORDER) or names[5:] not in ([], ["rrca"], ["rrca", "mission_assurance"]):
        raise ValueError("Traversal must start with the five ordered stages")
    for stage in data["stages"]:
        if (not set(stage["requirement_ids"]) <= set(ids)
                or not stage["requirement_ids"] or stage["artifact"] not in stage["files"]
                or stage["effect"]["file"] not in stage["files"]
                or stage["status"]["file"] not in stage["files"]
                or any(not re.fullmatch(r"[a-z][a-z0-9_-]*", label) for label in stage["files"])):
            raise ValueError(f"Invalid binding in {stage['name']}")
    return data


def stage_files(stage, base):
    files = {label: (base / source).resolve() for label, source in stage["files"].items()}
    if any(not path.is_file() for path in files.values()):
        raise FileNotFoundError(f"Missing native receipt in {stage['name']}")
    return files


def read_value(files, spec):
    return pointer(json.loads(files[spec["file"]].read_text(encoding="utf-8")), spec["pointer"])


def run_command(stage, base, execute):
    argv = stage.get("command")
    if not argv:
        return None
    if not execute or not isinstance(argv, list) or not argv or not all(isinstance(v, str) for v in argv):
        raise ValueError("Operator command requires --execute and an argv list")
    cwd = (base / stage.get("cwd", ".")).resolve()
    result = subprocess.run(argv, cwd=cwd, shell=False, capture_output=True,
                            timeout=stage.get("timeout_s", 120), check=False)
    receipt = {"argv": argv, "cwd": str(cwd), "exit_code": result.returncode,
               "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
               "stderr_sha256": hashlib.sha256(result.stderr).hexdigest()}
    if result.returncode:
        raise RuntimeError(f"Native command exited {result.returncode}: {receipt}")
    return receipt


def collect(stage, index, base, out, execute):
    command = run_command(stage, base, execute)
    files = stage_files(stage, base)
    native = read_value(files, stage["status"])
    status = stage["status"]["map"].get(str(native))
    if status not in ("PASS", "HOLD", "GAPS"):
        raise ValueError(f"Unmapped native status in {stage['name']}: {native}")
    for check in stage.get("checks", []):
        actual = read_value(files, check)
        if actual != check["equals"]:
            raise ValueError(f"Failed {stage['name']} check {check['pointer']}: {actual}")
    folder = out / "stages" / f"{index:02d}-{stage['name']}"
    folder.mkdir(parents=True, exist_ok=False)
    copied = {}
    for label, path in files.items():
        target = folder / f"{label}{path.suffix}"
        shutil.copyfile(path, target)
        copied[label] = {"ref": target.relative_to(out).as_posix(), "sha256": digest(target)}
    evidence = folder / "evidence-index.json"
    write_json(evidence, {"native_files": copied, "command": command})
    artifact = copied[stage["artifact"]]
    effect = read_value(files, stage["effect"])
    observed = effect if isinstance(effect, str) else json.dumps(effect, sort_keys=True)
    return {"name": stage["name"], "status": status, "artifact_ref": artifact["ref"],
            "sha256": artifact["sha256"], "observed_effect": observed,
            "evidence_ref": evidence.relative_to(out).as_posix(),
            "limitations": stage.get("limitations", [])}


def verify_stage(row, out):
    artifact = confined(out, row["artifact_ref"])
    evidence = confined(out, row["evidence_ref"])
    if digest(artifact) != row["sha256"]:
        raise ValueError(f"Changed artifact: {artifact}")
    for record in json.loads(evidence.read_text(encoding="utf-8"))["native_files"].values():
        if digest(confined(out, record["ref"])) != record["sha256"]:
            raise ValueError(f"Changed native receipt: {record['ref']}")
