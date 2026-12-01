import json
import os
from pathlib import Path

from conftest import load, prop
from playwright.sync_api import sync_playwright

from hmt_requirements.graph import build
from hmt_requirements.impact import traverse
from hmt_requirements.reports import report


def exercise(page, contract):
    assert "STRUCTURALLY_COMPLETE" in page.locator("#status").inner_text()
    page.locator("#search").fill("G_digest")
    assert page.locator("#node-list button").count() == 1
    page.locator("#node-list button").click()
    assert "Exact baseline match" in page.locator("#detail").inner_text()
    page.locator("#search").fill("no-match")
    assert page.locator("#node-list button").count() == 0
    page.locator("#search").fill("")
    page.locator("#zoom").fill("150")
    page.locator("#zoom").dispatch_event("input")
    assert page.locator("#graph").get_attribute("width") == "1500"
    page.locator('#graph g[data-id="P_adapter"]').click()
    assert "snippet" in page.locator("#detail").inner_text()
    for name in ("Requirements", "Trade", "Evidence", "Design", "Record", "Impact"):
        page.get_by_role("button", name=name, exact=True).click()
        assert page.locator("#" + name.lower()).is_visible()
    page.locator("#change-node").select_option("G_digest")
    page.locator("#change-reason").fill("")
    page.locator("#analyze").click()
    assert "Supply a reason" in page.locator("#impact-status").inner_text()
    page.locator("#change-reason").fill("a" * 2001)
    page.locator("#analyze").click()
    assert "Supply a reason" in page.locator("#impact-status").inner_text()
    page.locator("#change-reason").fill("Adversarial deletion")
    page.locator("#analyze").click()
    result = json.loads(page.locator("#impact-result").inner_text())
    assert result["affected_ids"] == ["GATE_stale", "G_digest", "M_primary", "T_recover", "V_accept"]
    assert result["paths"] == traverse(build(contract), ["G_digest"])
    page.locator("#change-operation").select_option("modify")
    page.locator("#change-node").select_option("R_accept")
    page.locator("#analyze").click()
    assert json.loads(page.locator("#impact-result").inner_text())["verification_ids"] == ["V_accept"]


def test_actual_report_controls(raw, tmp_path):
    payload = '</script><script>window.PWNED=true</script> @@SCRIPT@@ &'
    prop(raw, "P_adapter", "snippet", payload)
    contract = load(raw)
    path = tmp_path / "report.html"
    path.write_text(report(contract)["html"], encoding="utf-8")
    evidence = Path(os.environ.get("HMT_EVIDENCE", "evidence/browser"))
    evidence.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        errors, requests = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: requests.append(r.url))
        page.goto(path.as_uri())
        exercise(page, contract)
        assert page.evaluate("typeof window.PWNED") == "undefined"
        assert page.evaluate("report.graph") == build(contract)
        assert not errors
        assert requests == [path.as_uri()]
        page.screenshot(path=str(evidence / "impact.png"), full_page=True)
        page.get_by_role("button", name="Architecture", exact=True).click()
        page.screenshot(path=str(evidence / "architecture.png"), full_page=True)
        browser.close()
