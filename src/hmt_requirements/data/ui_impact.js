function traverse(model, roots) {
  var paths = Object.create(null), pending = roots.slice().sort();
  roots.forEach(function(r) { paths[r] = [r]; });
  while (pending.length) {
    var node = pending.shift();
    model.edges.forEach(function(e) {
      if (e.source === node && !Object.prototype.hasOwnProperty.call(paths, e.target)) {
        paths[e.target] = paths[node].concat([e.target]); pending.push(e.target);
      }
    });
  }
  var ordered = {};
  Object.keys(paths).sort().forEach(function(key) { ordered[key] = paths[key]; });
  return ordered;
}
function analyzeImpact() {
  var id = document.getElementById("change-node").value;
  var reason = document.getElementById("change-reason").value.trim();
  if (!reason || reason.length > 2000) {
    document.getElementById("impact-status").textContent = "Supply a reason of 1–2000 characters.";
    return;
  }
  var paths = traverse(graph, [id]);
  var result = {baseline_digest: graph.baseline_digest, hypothetical: true, baseline_modified: false,
    changes: [{node_id: id, operation: document.getElementById("change-operation").value, reason: reason}],
    paths: paths, affected_ids: Object.keys(paths), verification_ids: graph.nodes.filter(function(n) {
      return n.kind === "verification" && Object.prototype.hasOwnProperty.call(paths, n.id);
    }).map(function(n) { return n.id; }).sort()};
  document.getElementById("impact-result").textContent = JSON.stringify(result, null, 2);
  document.getElementById("impact-status").textContent = "Hypothetical impact calculated. Baseline unchanged.";
}
