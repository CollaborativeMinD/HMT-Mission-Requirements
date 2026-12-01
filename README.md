# HMT Mission Requirements

## Mission traversal

| Step | Repository | Handoff question and record |
| --- | --- | --- |
| 1 | [Mission Requirements](https://github.com/CollaborativeMinD/HMT-Mission-Requirements) | For requirement **x** and inputs **u**, declare expected effect **y**, evidence gate **e**, and falsifier. |
| 2 | [Architecture Platform](https://github.com/CollaborativeMinD/Policy-as-Code-Architecture-Platform) | Select and verify patterns that can produce **y**; carry selection, ZIP and receipt. |
| 3 | [Substrate Lab](https://github.com/CollaborativeMinD/Policy-as-Code-Substrate-Evaluation-Lab) | Admit scenario and record execution status, modeled substrate effect and fidelity. |
| 4 | [Governed Models](https://github.com/CollaborativeMinD/Policy-as-Code-Governed-Model-Families) | Run the admitted model/task; carry revision, inputs, result and receipt. |
| 5 | [Mission Assurance](https://github.com/CollaborativeMinD/HMT-Mission-Assurance) | Compare assembled effects and witnesses with **x**; record disposition and every finding. |
| 6 | [Reverse Root Cause Analysis](https://github.com/CollaborativeMinD/HMT-Reverse-Root-Cause-Analysis) | On a demonstrated contradiction, test causes, repair and regress; return to assurance. |

Turn mission needs into requirement IDs, inputs, effects, evidence gates and falsifiers. Keep trade-study gaps explicit. Use the [traversal guide](https://github.com/CollaborativeMinD/HMT-Mission-Requirements/blob/main/docs/mission-traversal.md) and [handoff schema](https://github.com/CollaborativeMinD/HMT-Mission-Requirements/blob/main/docs/mission-handoff-v1.schema.json) to index native receipts. The handoff links `x + u -> y -> e` across stages. Holds and gaps stay visible; a modeled or local effect is not a deployed effect. A clean scoped assurance review ends the run; a witnessed contradiction enters RRCA and returns for review.

The [optional traversal runner](examples/mission-traversal/README.md) checks native receipts and assembles the handoff without importing the peer repositories.


Traceable mission requirements, architecture graphs, sourced trade studies and hypothetical
change impact. A concise skill and stateless stdio MCP server implement structural checks
from Requirements Engineering Policy 3.0.0 and produce an interactive offline report.

The JSON graph is the modeling contract. SysML interoperability is excluded by owner choice.
The tool distinguishes complete plan structure from submitted execution records. It grants
no admission authority, proves no source authenticity and executes no target effects.

Install Python 3.12+ and the wheel, then run:

```text
hmt-mission-requirements example
hmt-mission-requirements schema
hmt-mission-requirements evaluate requirements.json --out new-report-directory
hmt-mission-requirements install-skill /new/path/hmt-mission-requirements
```

Save `example` output as a starting point. Its synthetic design contains no execution
evidence. Use the live schema to author your own scope, sources, gates and model.

Configure an MCP host with an absolute installed executable path:

```json
{"mcpServers":{"hmt-mission-requirements":{"command":"/absolute/path/hmt-mission-requirements-mcp","args":[]}}}
```

| Tool | Observable result |
| --- | --- |
| inspect_requirements | Policy gaps, source integrity, record consistency and canonical graph |
| evaluate_trade_study | Complete candidate/criterion matrix and four ordered recommendations |
| analyze_change_impact | Baseline-bound hypothetical downstream paths and affected tests |
| emit_architecture_report | Assessment JSON, Markdown and self-contained interactive HTML |

The report includes segmented views, search, graph zoom and scroll, node details, inert
snippets, the complete record and an adversarial change-impact tab. Missing support stays
visible. Rejected alternatives remain in the matrix. Changes never mutate the baseline.

Read [SKILL.md](SKILL.md) for agent use, [contract](references/contract.md) for data semantics,
[policy mapping](references/policy.md) for admission boundaries, and [Runbook.md](Runbook.md)
for qualification. Mission Assurance evaluates operational claims; RRCA investigates
contradictions. Each peer retains its own schema and authority boundary.

Development uses `python -m uv sync --locked --group dev`, `npm ci --ignore-scripts`,
`python -m playwright install chromium` and `python -m pytest`. JavaScript instrumentation
is a development dependency only. Runtime uses Python, Pydantic and the official MCP SDK.
CI lives in `.forgejo/workflows/`; there is no GitHub Actions workflow.
