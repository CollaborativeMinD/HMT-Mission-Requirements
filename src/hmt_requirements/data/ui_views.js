function table(parent, headers, rows) {
  var wrap = element("div", undefined, parent); wrap.className = "scroll";
  var t = element("table", undefined, wrap), head = element("tr", undefined, element("thead", undefined, t));
  headers.forEach(function(h) { element("th", h, head); });
  var body = element("tbody", undefined, t);
  rows.forEach(function(row) {
    var tr = element("tr", undefined, body);
    row.forEach(function(v) { element("td", String(v), tr); });
  });
}
function jsonPanel(parent, title, value) {
  var panel = element("div", undefined, parent); panel.className = "panel";
  element("h2", title, panel); element("pre", JSON.stringify(value, null, 2), panel);
}
function populateViews() {
  var r = document.getElementById("requirements-body");
  table(r, ["ID", "State", "Declaration"], report.contract.nodes.filter(function(n) { return n.kind === "requirement"; }).map(function(n) { return [n.id, n.state, n.label]; }));
  jsonPanel(r, "Findings", report.findings); jsonPanel(r, "Policy bindings", report.contract.facets);
  var trade = document.getElementById("trade-body"), study = report.trade_study;
  jsonPanel(trade, study.question, study.recommendations);
  table(trade, ["Candidate", "Disposition", "Rationale"], study.candidates.map(function(c) { return [c.label, c.disposition, c.rationale]; }));
  table(trade, ["Candidate", "Criterion", "Status", "Judgment"], study.cells.map(function(c) { return [c.candidate_id, c.criterion_id, c.status, c.judgment]; }));
  jsonPanel(trade, "Assumptions, validity and change triggers", {assumptions: study.assumptions, validity: study.validity_conditions, triggers: study.change_triggers});
  var evidence = document.getElementById("evidence-body");
  jsonPanel(evidence, "Source integrity", report.sources); jsonPanel(evidence, "Observations", report.observations);
  report.contract.nodes.filter(function(n) { return n.kind === "design"; }).forEach(function(n) {
    jsonPanel(document.getElementById("design-body"), n.label, n);
  });
  document.getElementById("record-body").textContent = JSON.stringify(report, null, 2);
}
