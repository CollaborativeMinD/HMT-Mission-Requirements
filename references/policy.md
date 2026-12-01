# Policy mapping and limits

The supplied Requirements Engineering Policy 3.0.0 is authoritative. This implementation
checks structure and record consistency. Human review settles semantic adequacy, honest
applicability, model validity, source incentives, authority and real-world effectiveness.

| Policy | Required treatment | Implementation |
| --- | --- | --- |
| RE-001 | Actor, action, object, condition, observable acceptance and stable verification links | requirement, operation, verification nodes |
| RE-002 | Scope, units and bases, authority, finite tasks/gates and done | contract context and constraint nodes |
| RE-003 | Performance, security, availability, consistency, scalability, reliability | six quality categories; criterion or explicit applicability rationale |
| RE-004 | Business/substrate, feedback, user/actuator, service effect, environment | five entity categories; identity, cardinality, distribution, authority |
| RE-005 | Capacity, timing, topology, hardware state and uncertainty | five substrate categories; value, unit, basis and provenance or unknown |
| RE-006 | Dependency guarantees/resources; P/A/C/E/T, guards and recovery | dependency-to-mode links, typed transitions, guard links, separate T restart authority |
| RE-007 | Suitable mathematical/physical model and valid domain | model expression, assumptions, domain; equation family/ID when applicable |
| RE-008 | Ontology, typed relationships, identity, authority, cardinality and control flow | closed node/property/relation vocabulary, resolved references, canonical JSON graph |
| RE-009 | APIs, webhooks, queues, schedulers, filters, routers, switches | seven interface categories with input/output/routing/rejection or explicit rationale |
| RE-010 | Bounded sourced comparison, fallback order, uncertainty and rejected options | full Cartesian matrix, quotations, four ordered recommendation roles |
| RE-011 | Design pattern composition and relevant snippets | inert design records with illustrative/planned/executed claim level |
| RE-012 | Self-contained interactive architecture report and adversarial review | segmented HTML, search, scroll/zoom, detail, snippets, hypothetical impact |

SysML interoperability and export are excluded by explicit owner direction. This changes
no other RE-008 requirement. A facet must bind a relevant element; a label alone does not
make the subject complete. `unknown` produces a gap. `not_applicable` retains a rationale;
the evaluator cannot determine whether that rationale is honest or sufficient.

Trade limits are inclusive: 4–12 candidates, 1–16 criteria, 1–32 source references. A source
needs supplied content, its SHA-256 and a verbatim quotation within that content. The tool
does not retrieve URLs. `SUPPORTED` means an integrity-checked source is linked; it does
not mean the text entails the judgment. All candidates, including `OUT_OF_SCOPE_RECC`,
retain every criterion cell. A missing/unsupported cell is `INSUFFICIENT_EVIDENCE`.

PACE-T records describe the design's state transitions. The evaluator does not operate a
stateful controller. Terminal exit requires a distinct restart authority declaration.
Actual enforcement must be witnessed at the receiver before claiming a safe transition.
