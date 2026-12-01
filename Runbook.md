# Build and review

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

For cross-repository receipt collection, follow the [optional runner guide](examples/mission-traversal/README.md). Use a reviewed plan and a new output directory; resume only from a verified checkpoint.


Run from this package root. Python 3.12 or newer is the intended package interface;
qualification records name the Python and operating system actually exercised.

1. Execute `python scripts/tracer.py`. Retain its immutable receipt before full construction.
2. Run `python -m uv sync --locked --group dev`, `npm ci --ignore-scripts`, then
   `.venv/Scripts/python -m playwright install chromium` on Windows.
3. Choose a fresh evidence directory for each campaign. Set `HMT_EVIDENCE` to its `browser`
   subdirectory. Run pytest with `--cov --cov-report=json:DIR/coverage.json
   --junitxml=DIR/tests.xml`. The installed skill test is explicitly deferred in editable
   mode; it must pass in the fresh-wheel lane.
4. Run `.venv/Scripts/python scripts/check_release.py DIR` once per new directory. It
   checks actual branch ratios, source spans, schema parity, and the retained SQL matrix.
5. Build the wheel with `python -m uv build --wheel`. Install into a new environment and
   run test_e2e_cli.py, test_integration_mcp.py, test_e2e_browser.py and
   test_installed_skill.py from outside the checkout. Confirm imports resolve there.
6. Run the skill validator. Review policy bindings and the report in an actual browser.
7. Rerun every previously passing gate at each authored task boundary and final completion.

The task plan defines the finite gate set. Reports are projections of the canonical graph.
Hypothetical removals and modifications do not change the approved input contract. Missing
evidence, invalid sources, and unqualified external producers remain explicit.

Store exports in a new directory. Do not overwrite an investigation or a prior gate receipt.
Use authorized host tools to collect observations. The MCP server performs no target I/O.
Forgejo CI is separate evidence; a local passing suite is never labeled as a Forgejo run.

The checked-in Forgejo workflow uses a dedicated native Windows runner labeled
`hmt-requirements-windows`. Only trusted revisions may use that host runner. It runs the
receiver/browser suite, verifies coverage and schema, and tests a fresh wheel. It publishes
Forgejo artifacts and retains station copies beneath `%LOCALAPPDATA%/HMT-Mission-Requirements/
ci-evidence/COMMIT/`. Native host jobs run with their host account's authority.

The original pre-build tracer is `evidence/tracer/20261201T053017507612Z.json`. Later tracer
receipts never replace it. Earlier failed test logs are retained. The initial browser
failure compared serialization order instead of graph content; the corrected oracle checks
the parsed graph. Instrumentation initially used a CSP-blocked global lookup; its fix uses
the existing window explicitly. The structural parser required a portable regex character
class in the instrumentation helper. None of these findings was suppressed from evidence.

Peer observations under `evidence/peers/` use native Mission Assurance and RRCA contracts.
Mission Assurance covers only three local receiver cases. The RRCA negative handoff must
stay incomplete when external causal evidence is absent. Those receipts are not proof of
an investigated external system or of a verified repair. The source policy bundle's
separate machine manifest was not supplied; only the supplied Markdown was reviewed.
