# HMT Mission Requirements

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
