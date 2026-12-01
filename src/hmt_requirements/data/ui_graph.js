"use strict";
var report = JSON.parse(document.getElementById("payload").textContent);
var graph = report.graph;
function element(tag, text, parent) {
  var item = document.createElement(tag);
  if (text !== undefined) { item.textContent = text; }
  if (parent) { parent.appendChild(item); }
  return item;
}
function showDetail(node) {
  document.getElementById("detail").textContent = JSON.stringify(node, null, 2);
}
function svgElement(tag, attrs, parent) {
  var item = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.keys(attrs).forEach(function(key) { item.setAttribute(key, attrs[key]); });
  parent.appendChild(item);
  return item;
}
function drawGraph() {
  var query = document.getElementById("search").value.toLowerCase();
  var nodes = graph.nodes.filter(function(n) { return (n.id + " " + n.label + " " + n.kind).toLowerCase().indexOf(query) >= 0; });
  var svg = document.getElementById("graph");
  var list = document.getElementById("node-list");
  svg.textContent = ""; list.textContent = "";
  var points = {}, columns = Math.max(1, Math.min(4, nodes.length));
  var height = Math.max(200, Math.ceil(nodes.length / columns) * 90);
  var scale = Number(document.getElementById("zoom").value) / 100;
  svg.setAttribute("viewBox", "0 0 1000 " + height);
  svg.setAttribute("width", 1000 * scale); svg.setAttribute("height", height * scale);
  nodes.forEach(function(n, i) { points[n.id] = {x: (i % columns) * 245 + 10, y: Math.floor(i / columns) * 90 + 15}; });
  graph.edges.forEach(function(e) {
    var a = points[e.source], b = points[e.target];
    if (a && b) { svgElement("line", {x1: a.x + 110, y1: a.y + 30, x2: b.x + 110, y2: b.y + 30}, svg); }
  });
  nodes.forEach(function(n) { drawNode(svg, n, points[n.id], list); });
  document.getElementById("count").textContent = nodes.length + " / " + graph.nodes.length + " elements";
}
function drawNode(svg, node, point, list) {
  var g = svgElement("g", {"data-id": node.id}, svg);
  svgElement("rect", {x: point.x, y: point.y, width: 225, height: 62, rx: 7}, g);
  svgElement("text", {x: point.x + 8, y: point.y + 25}, g).textContent = node.id;
  svgElement("text", {x: point.x + 8, y: point.y + 45}, g).textContent = node.kind;
  g.addEventListener("click", function() { showDetail(node); });
  var button = element("button", node.id, list);
  button.addEventListener("click", function() { showDetail(node); });
}
