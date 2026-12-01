# Contract and invocation

Use `hmt-mission-requirements example` to obtain a synthetic planning example and `schema`
to obtain the live JSON schema. The example contains no execution evidence. It does not
certify the described receiver or substitute for the project's own requirements.

`evaluate INPUT.json --out NEW_DIRECTORY` exports assessment.json, graph.json, report.md
and report.html. Exit codes: 0 structurally complete; 2 explicit gaps; 3 invalid input or
unavailable output. Existing directories are never overwritten. Keep the original receipts.

MCP command: `hmt-mission-requirements-mcp`, stdio transport, no arguments or credentials.
Use an absolute executable path in the host's MCP configuration. The server publishes its
current input/output schemas through tools/list. Tools accept `{ "contract": ... }`:

- `inspect_requirements`: plan findings, source checks, observations, graph and full input.
- `evaluate_trade_study`: complete comparison matrix and ordered declarations.
- `emit_architecture_report`: assessment, Markdown and interactive HTML in the response.
- `analyze_change_impact`: also requires `proposal` with baseline_digest and 1–32 changes
  (`node_id`, `operation`: remove or modify, `reason`). The returned paths include changed
  roots and reachable consumers. Both operations mark potential impact, without rewriting
  the baseline or guessing replacement behavior. Cycles terminate; duplicate/unknown roots
  and stale digests fail closed.

IDs are ASCII names of at most 64 characters, globally unique. References resolve within
the request. AUTO_, POLICY_ and CELL_ prefixes are reserved. Extra fields, wrong types,
nonfinite values, unknown properties and invalid study bounds fail validation. Canonical
requests are limited to 1 MiB after the SDK parses its framing. This is not a pre-parser
network memory limit. CLI input rejects duplicate JSON keys; use trusted framing for stdio.

The contract carries as_of, max_age_seconds, baseline and environment. Freshness is judged
relative to the caller's explicit as_of, not the server clock. Evidence content is a JSON
witness with verification_id, actual, method (executed or narrative), producer, run_id and
case_id. Records must match context, hash, expected string and time bounds. Conflicting
observations remain CONTRADICTORY. RECORD_CONSISTENT is not authenticated execution.

The zero-trust boundary means validation on every invocation, inert source content, no
ambient task state and no target effects. It does not provide identity, transport auth,
an admission service, signed receipts, secrets custody or an execution sandbox. Run stdio
under the least-privileged host account appropriate to the client.
