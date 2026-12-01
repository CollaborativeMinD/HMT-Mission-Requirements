# Qualification boundaries

Follow TASK_PLAN.md and Runbook.md in the repository. Preserve the initial tracer before
expansion. Rerun the finite prior gate set at authored task boundaries and final completion.
Retain failures and exact seven-column gate/investigation ledgers. Do not relabel an
incomplete investigation as a validated repair.

Apply RRCA 5.0.0, V&V 4.1.0, Structural Complexity 3.0.0, PACE-T 3.0.0 and Mission Assurance
1.0.0 within their declared boundaries. Qualify the observable effect at the receiver.
Keep a complete SQL CROSS JOIN candidate table with explicit applicability. Separate
unit, regex, integration and end-to-end tests. Include negative cases, boundary cases,
stale context, mutation and interventions on claimed dependency edges.

Python physical module lines: nominal 0–99; watch 100–149; refactor 150–179; block >=180.
Python AST function spans: nominal 0–44; watch 45–49; refactor 50–59; block >=60.
Apply the same bands to JS using esprima AST start/end line spans. Include shipped source,
tests and scripts. Report actual branch coverage, not a combined line/branch percentage;
the required threshold for governed software is >=90%.

Exercise real stdio, actual installed wheels and actual browser controls. Measure JavaScript
branches with Istanbul AST instrumentation in Chromium, alongside the uninstrumented report
interaction tests. V8 range coverage is not a branch denominator. Use Forgejo for CI.
Do not enable GitHub Actions.

The package emits findings and static artifacts. It does not execute external architecture
models, certify physical dynamics or deploy infrastructure. Evidence for that work belongs
to its own bounded campaign, with explicit authority and independent observations.
