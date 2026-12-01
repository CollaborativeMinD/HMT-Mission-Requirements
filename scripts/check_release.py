"""Check actual coverage ratios, source bands, schema parity and candidate completion."""

import json
from pathlib import Path

from campaign import build
from complexity import acceptable, measure
from jsonschema import validate

from hmt_requirements.codec import canonical
from hmt_requirements.contract import Contract
from hmt_requirements.example import example
from hmt_requirements.server import TOOLS


def verify(root, evidence):
    totals = json.loads((evidence / "coverage.json").read_text())["totals"]
    branch = 100 * totals["covered_branches"] / totals["num_branches"]
    javascript = json.loads((evidence / "browser/branches.json").read_text())["percent"]
    rows = measure(root)
    (evidence / "structure.json").write_text(json.dumps(rows, indent=2))
    schema = Contract.model_json_schema()
    validate(example(), schema)
    schemas = {"contract": schema, "tools": {name: {"input": value[0].model_json_schema(),
                "output": value[1].model_json_schema()} for name, value in TOOLS.items()}}
    expected = json.loads((root / "schemas/contracts.json").read_text())
    campaign = build(evidence / "campaign.sqlite", evidence / "tests.xml")
    result = {"python_branch_percent": branch, "javascript_branch_percent": javascript,
              "source_bands_pass": acceptable(rows), "schema_parity": expected == schemas,
              "candidate_rows": len(campaign), "campaign_pass": all(r[4] in {"PASS", "NOT_APPLICABLE"} for r in campaign)}
    result["pass"] = branch >= 90 and javascript >= 90 and all(result[k] for k in
        ("source_bands_pass", "schema_parity", "campaign_pass"))
    (evidence / "verification.json").write_text(canonical(result))
    if not result["pass"]:
        raise ValueError("Qualification gate failed")
    return result


if __name__ == "__main__":
    import sys
    print(canonical(verify(Path.cwd(), Path(sys.argv[1]))))
