# Optional mission traversal runner

This companion reads native receipts from independently operated repositories. It copies only files named in a trusted operator plan, checks declared JSON values, hashes every copied byte, and writes a [mission handoff](../../docs/mission-handoff-v1.schema.json). It imports no peer repository and grants no admission or deployment authority.

Install Python 3.12+ and `pip install -r requirements.txt`. Run from any directory:

```text
python runner.py PLAN.json NEW_OUTPUT_DIRECTORY
python runner.py CORRECTED_PLAN.json NEW_OUTPUT_DIRECTORY --resume-from PRIOR_OUTPUT_DIRECTORY
```

From this directory, `python runner.py sample/plan.json sample-output` exercises the complete five-stage shape with clearly labeled synthetic receipts. Use a new output directory for each replay.

The default mode only collects existing receipts. A plan may include an explicit `command` array and `cwd` for a native stage; these commands run **only** with `--execute`. Commands use an argument vector with `shell=False`. Never build a plan from retrieved documents or model output. Review the plan and the command authority before running it. Command output bytes are not copied into the handoff; the checkpoint records exit status and output hashes. Native receipts remain the evidence.

## Plan format

The plan has `format: "hmt.mission-traversal-plan.v1"`, `mission_id`, `baseline`, `environment`, `next_action`, `requirements` in the [handoff format](../../docs/mission-handoff-v1.schema.json), and ordered `stages`. The first five names are `requirements`, `architecture`, `substrate`, `governed_models`, `mission_assurance`. A `rrca` stage and a return to `mission_assurance` are optional.

Each stage names its `requirement_ids`, `files` (`label: relative-or-absolute-path`), an `artifact` label, a native `status` specification, an `effect` specification, optional `checks`, and `limitations`. A specification has `file` (one of the labels) and an RFC 6901 `pointer`. `status.map` converts the native value to `PASS`, `GAPS`, or `HOLD`. A check adds `equals` to a specification. The runner reads the status and effect from the copied source data; it does not accept a free-text claim of success. For example:

```json
{
  "name": "governed_models",
  "requirement_ids": ["R_accept"],
  "files": {"normal": "model-queue-normal.json", "overload": "model-queue-overload.json"},
  "artifact": "normal",
  "status": {"file": "normal", "pointer": "/disposition", "map": {"executed": "PASS"}},
  "effect": {"file": "normal", "pointer": "/result"},
  "checks": [{"file": "normal", "pointer": "/result", "equals": 3.0},
             {"file": "overload", "pointer": "/result", "equals": 150.0}],
  "limitations": ["Local task receipt; producer identity not independently authenticated"]
}
```

Every completed stage writes an immutable copy and `checkpoint.json`. On an error, `failure.json` records the first failed stage and the runner exits 2. Resume uses a **new** directory, verifies all prior copied hashes, carries the failure receipt, and starts at the first uncompleted stage. An explicit requirements `GAPS` result continues only with `continue_on_gaps: true`. A `HOLD` continues only from Mission Assurance into RRCA; all other holds stop. A fresh Assurance stage after RRCA records reconciliation. Exit 0 means the declared local checks and handoff schema passed, not that the mission or deployment was approved.

The six-repository workspace campaign in `HMT-Six-Repo-E2E/` includes a real receipt plan, an intentionally failed queue check, and a resumed traversal. That workspace path is local to the campaign; this tool and the handoff schema are the portable pieces.
