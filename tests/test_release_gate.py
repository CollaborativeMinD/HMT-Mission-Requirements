import importlib.util
import json
import sys
from pathlib import Path

import pytest


def test_release_gate_detects_drift(tmp_path, monkeypatch):
    root = Path.cwd()
    monkeypatch.syspath_prepend(str(root / "scripts"))
    spec = importlib.util.spec_from_file_location("check_release", root / "scripts/check_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cases = sys.modules["campaign"].CASES
    (tmp_path / "tests.xml").write_text("<testsuite>" + "".join('<testcase name="' + name + '"/>'
        for name in set(cases.values())) + "</testsuite>")
    (tmp_path / "coverage.json").write_text(json.dumps({"totals": {"covered_branches": 91, "num_branches": 100}}))
    (tmp_path / "browser").mkdir()
    (tmp_path / "browser/branches.json").write_text('{"percent": 94}')
    assert module.verify(root, tmp_path)["pass"]
    failed = tmp_path / "failed"
    failed.mkdir()
    (failed / "browser").mkdir()
    for file in ("coverage.json", "tests.xml", "browser/branches.json"):
        (failed / file).write_bytes((tmp_path / file).read_bytes())
    (failed / "coverage.json").write_text(json.dumps({"totals": {"covered_branches": 89, "num_branches": 100}}))
    with pytest.raises(ValueError, match="Qualification gate failed"):
        module.verify(root, failed)
