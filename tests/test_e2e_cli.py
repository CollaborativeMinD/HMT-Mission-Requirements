import json
import subprocess
import sys

from hmt_requirements.cli import main


def invoke(*args, cwd=None):
    return subprocess.run([sys.executable, "-m", "hmt_requirements.cli", *map(str, args)],
                          cwd=cwd, capture_output=True, text=True, timeout=60)


def test_cli_artifacts(tmp_path):
    source = invoke("example")
    assert source.returncode == 0
    model = json.loads(source.stdout)
    (tmp_path / "in.json").write_text(json.dumps(model), encoding="utf-8")
    target = tmp_path / "export"
    result = invoke("evaluate", tmp_path / "in.json", "--out", target, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert {p.name for p in target.iterdir()} == {"report.html", "report.md", "graph.json", "assessment.json"}
    assessment = json.loads((target / "assessment.json").read_text())
    assert assessment["observations"][0]["status"] == "UNVERIFIED"
    assert invoke("evaluate", tmp_path / "in.json", "--out", target).returncode == 3
    model["facets"] = []
    (tmp_path / "in.json").write_text(json.dumps(model), encoding="utf-8")
    assert invoke("evaluate", tmp_path / "in.json", "--out", tmp_path / "gaps").returncode == 2


def test_cli_schema_and_invalid(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(sys, "argv", ["hmt", "schema"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["additionalProperties"] is False
    path = tmp_path / "bad.json"
    path.write_text('{"x":1,"x":2}')
    assert invoke("evaluate", path, "--out", tmp_path / "never").returncode == 3
    assert not (tmp_path / "never").exists()
