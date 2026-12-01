import json
import os
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright
from test_e2e_browser import exercise

from hmt_requirements.reports import report


def test_instrumented_browser_branches(contract, tmp_path):
    source, target = tmp_path / "original.html", tmp_path / "instrumented.html"
    source.write_text(report(contract)["html"], encoding="utf-8")
    subprocess.run(["node", "scripts/instrument.cjs", str(source), str(target)], check=True, timeout=30)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(target.as_uri())
        exercise(page, contract)
        coverage = page.evaluate("window.__coverage__")
        browser.close()
    counts = [n for file in coverage.values() for branch in file["b"].values() for n in branch]
    covered = sum(n > 0 for n in counts)
    evidence = Path(os.environ.get("HMT_EVIDENCE", "evidence/browser"))
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / "istanbul.json").write_text(json.dumps(coverage), encoding="utf-8")
    summary = {"method": "Istanbul AST branch instrumentation; actual Chromium controls",
               "covered": covered, "total": len(counts), "percent": 100 * covered / len(counts)}
    (evidence / "branches.json").write_text(json.dumps(summary), encoding="utf-8")
    assert summary["percent"] >= 90, summary
