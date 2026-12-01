import importlib.util
from pathlib import Path

import pytest


def script(name):
    spec = importlib.util.spec_from_file_location(name, Path("scripts") / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_structural_limits():
    module = script("complexity")
    rows = module.measure(Path.cwd())
    import json
    Path("evidence/structure.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    assert module.acceptable(rows), [r for r in rows if not module.acceptable([r])]


@pytest.mark.parametrize("lines,expected", [(99, "NOMINAL"), (100, "WATCH"), (149, "WATCH"),
    (150, "REFACTOR"), (179, "REFACTOR"), (180, "BLOCK")])
def test_source_span_boundaries(lines, expected):
    assert script("complexity").band(lines) == expected


@pytest.mark.parametrize("lines,expected", [(44, "NOMINAL"), (45, "WATCH"), (49, "WATCH"),
    (50, "REFACTOR"), (59, "REFACTOR"), (60, "BLOCK")])
def test_function_span_boundaries(lines, expected):
    assert script("complexity").band(lines, True) == expected


def test_campaign_complete(tmp_path):
    module = script("campaign")
    junit = tmp_path / "results.xml"
    cases = "".join('<testcase name="' + name + '"/>' for name in set(module.CASES.values()))
    junit.write_text("<testsuite>" + cases + "</testsuite>")
    rows = module.build(tmp_path / "matrix.sqlite", junit)
    assert len(rows) == 16
    assert sum(r[4] == "PASS" for r in rows) == 13
    assert sum(r[4] == "NOT_APPLICABLE" for r in rows) == 3
    junit.write_text('<testsuite><testcase name="test_real_stdio"><failure/></testcase></testsuite>')
    failed = module.build(tmp_path / "failed.sqlite", junit)
    assert any(r[4] == "NOT_RUN" for r in failed)
    assert any(r[4] == "FAIL_OR_SKIPPED" for r in failed)


def test_tracer_append_only(monkeypatch, tmp_path):
    module = script("tracer")
    monkeypatch.chdir(tmp_path)
    module.main()
    module.main()
    receipts = list((tmp_path / "evidence/tracer").glob("*.json"))
    assert len(receipts) == 2


def test_exact_append_only_ledger(tmp_path):
    import sqlite3
    from contextlib import closing
    module = script("ledger")
    path = tmp_path / "ledger.sqlite"
    for status in ("FAIL", "PASS"):
        module.append(path, "cumulative_gate_ledger", ["task", "G-TEST", "RE-012", status, "receipt", "hash"])
    module.append(path, "investigation_log", ["incident", "guard", "observed", "edge", "test", "separate states"])
    with closing(sqlite3.connect(path)) as db:
        columns = [r[1] for r in db.execute("PRAGMA table_info(cumulative_gate_ledger)")]
        assert tuple(columns) == module.GATE_COLUMNS
        assert db.execute("SELECT status FROM cumulative_gate_ledger ORDER BY rowid").fetchall() == [("FAIL",), ("PASS",)]
    with pytest.raises(ValueError):
        module.append(path, "cumulative_gate_ledger", [])
    assert len(module.file_hash(path)) == 64
