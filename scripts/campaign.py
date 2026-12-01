"""Retain the complete SQL candidate space and bind applicable rows to tests."""

import sqlite3
import xml.etree.ElementTree as ET
from contextlib import closing

INGRESS = ("logic", "stdio", "cli", "browser")
OBLIGATIONS = ("plan", "rejection", "impact", "integrity")
CASES = {
    ("logic", "plan"): "test_complete_is_not_execution",
    ("logic", "rejection"): "test_stale_baseline",
    ("logic", "impact"): "test_causal_edge_intervention",
    ("logic", "integrity"): "test_consistent_record_not_identity_proof",
    ("stdio", "plan"): "test_real_stdio", ("stdio", "rejection"): "test_real_stdio",
    ("stdio", "impact"): "test_real_stdio", ("stdio", "integrity"): "test_real_stdio",
    ("cli", "plan"): "test_cli_artifacts", ("cli", "rejection"): "test_cli_schema_and_invalid",
    ("browser", "plan"): "test_actual_report_controls", ("browser", "impact"): "test_actual_report_controls",
    ("browser", "integrity"): "test_actual_report_controls",
}
EXCLUSIONS = {("cli", "impact"): "CLI exports reports; interactive proposals belong to browser or MCP.",
              ("cli", "integrity"): "CLI does not collect execution witnesses; pure evaluator owns record checks.",
              ("browser", "rejection"): "Report has a validated immutable embedded snapshot; no contract ingress form."}


def build(path, junit):
    outcomes = {}
    for case in ET.parse(junit).getroot().iter("testcase"):
        outcomes[case.attrib["name"]] = "PASS" if not list(case) else "FAIL_OR_SKIPPED"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE ingress(name TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE obligation(name TEXT PRIMARY KEY)")
        db.executemany("INSERT INTO ingress VALUES (?)", [(x,) for x in INGRESS])
        db.executemany("INSERT INTO obligation VALUES (?)", [(x,) for x in OBLIGATIONS])
        db.execute("CREATE TABLE campaign AS SELECT i.name AS ingress, o.name AS obligation FROM ingress i CROSS JOIN obligation o")
        for definition in ("applicability TEXT", "case_name TEXT", "status TEXT", "reason TEXT"):
            db.execute("ALTER TABLE campaign ADD COLUMN " + definition)
        for ingress, obligation in db.execute("SELECT ingress,obligation FROM campaign").fetchall():
            key = (ingress, obligation)
            case = CASES.get(key)
            status = outcomes.get(case, "NOT_RUN") if case else "NOT_APPLICABLE"
            reason = "Observed test case in supplied JUnit" if case else EXCLUSIONS[key]
            db.execute("UPDATE campaign SET applicability=?,case_name=?,status=?,reason=? WHERE ingress=? AND obligation=?",
                       ("APPLICABLE" if case else "EXCLUDED", case, status, reason, *key))
        return db.execute("SELECT * FROM campaign ORDER BY ingress,obligation").fetchall()
