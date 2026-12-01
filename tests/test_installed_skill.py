import importlib.resources
import subprocess
import sys

import pytest


def test_installed_skill_bundle(tmp_path):
    target = tmp_path / "hmt-mission-requirements"
    root = importlib.resources.files("hmt_requirements").joinpath("data")
    if not root.joinpath("SKILL.md").is_file():
        pytest.skip("Skill resource installation is exercised in the required fresh-wheel lane.")
    result = subprocess.run([sys.executable, "-m", "hmt_requirements.cli", "install-skill", str(target)],
                            capture_output=True, timeout=30)
    assert result.returncode == 0
    assert (target / "SKILL.md").read_text(encoding="utf-8") == root.joinpath("SKILL.md").read_text(encoding="utf-8")
    assert {p.name for p in (target / "references").iterdir()} == {"contract.md", "policy.md", "qualification.md"}
    repeated = subprocess.run([sys.executable, "-m", "hmt_requirements.cli", "install-skill", str(target)],
                              capture_output=True, timeout=30)
    assert repeated.returncode == 3
