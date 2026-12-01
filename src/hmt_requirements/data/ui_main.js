var views = ["architecture", "requirements", "trade", "evidence", "design", "impact", "record"];
views.forEach(function(id, index) {
  var button = element("button", id.charAt(0).toUpperCase() + id.slice(1), document.getElementById("tabs"));
  button.setAttribute("aria-selected", String(index === 0));
  button.addEventListener("click", function() {
    views.forEach(function(view) { document.getElementById(view).hidden = view !== id; });
    Array.from(document.querySelectorAll("#tabs button")).forEach(function(b) { b.setAttribute("aria-selected", String(b === button)); });
  });
});
document.getElementById("scope").textContent = report.contract.scope;
document.getElementById("status").textContent = report.plan_status + " · " + report.findings.length + " findings";
document.getElementById("search").addEventListener("input", drawGraph);
document.getElementById("zoom").addEventListener("input", drawGraph);
graph.nodes.forEach(function(n) {
  var option = element("option", n.id + " · " + n.kind, document.getElementById("change-node")); option.value = n.id;
});
document.getElementById("analyze").addEventListener("click", analyzeImpact);
populateViews(); drawGraph();
