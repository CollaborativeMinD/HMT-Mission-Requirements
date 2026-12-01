# Mission traversal and handoff

Start with the requirement and its falsifier. Carry the same requirement ID through every stage. The stages retain their own native contracts; the [handoff schema](mission-handoff-v1.schema.json) is an index of their outputs, not an admission token or a replacement for their receipts.

The [optional traversal runner](../examples/mission-traversal/README.md) checks native receipts, preserves the first failure, and resumes from a verified checkpoint. Each repository still runs independently. The runner can invoke explicit operator-authored commands only when `--execute` is supplied; it never takes commands from evidence.

| Order | Owner | Question | Carry forward |
| --- | --- | --- | --- |
| 1 | HMT Mission Requirements | What must be true for inputs **u**? | Traceable requirement **x**, expected effect **y**, evidence gate **e**, falsifier, architecture graph and gaps |
| 2 | PaC Architecture Platform | Which qualified patterns realize **y**? | Selection TOML, exported ZIP, verification receipt, witnessed pattern effects |
| 3 | PaC Substrate Lab | Does the selected substrate meet the scenario's physical and timing bounds? | Admitted scenario digest, execution status, modeled disposition and metrics; record fixture fidelity |
| 4 | PaC Governed Model Families | Which admitted model computes the decision for these inputs? | Model identity, active revision, task inputs, result and receipt |
| 5 | HMT Mission Assurance | Do the assembled effects satisfy **x** in the named baseline and environment? | Scoped disposition, all findings, missing witnesses and regression obligations |
| 6 | HMT Reverse Root Cause Analysis | If an effect contradicts **y**, what upstream condition explains it? | Five-question integrity audit, intervention witnesses, bounded repair and cumulative regression state |

For each requirement, write `x + u -> y -> e` before selecting a pattern. The handoff links each stage's effect and evidence to that requirement ID. Keep source provenance, native policy/revision digests and limitations. A stage with a denied admission, unresolved gap, or unverified effect cannot silently become a downstream pass. Model evaluations and local fixtures do not establish deployed hardware behavior. Mission Assurance does not authorize promotion. A clean scoped assessment ends the traversal; a demonstrated contradiction goes to RRCA, whose repair returns to the affected stage and then to Mission Assurance for a fresh review. Missing evidence stays an assurance gap until collected; do not manufacture an RRCA incident.

The six-repository local campaign in the workspace's `HMT-Six-Repo-E2E/` directory shows the handoff with a passing lane, a failing lane, and reconciliation. Its paths are workspace-local; the portable interface is this schema plus each repository's native receipt.
