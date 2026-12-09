/* Display frozen estimates only. D3 does not rerun the economic analysis. */
(() => {
  "use strict";

  const data = JSON.parse(document.getElementById("chart-data").textContent);
  const svg = d3.select("#chart");
  const tooltip = d3.select("#tooltip");
  const ink = "#1d2c34";
  const muted = "#61717b";
  const grid = "#dce3e5";
  const roman = '"Latin Modern Roman", Georgia, serif';
  const fmt = (n, digits) => Number(n).toFixed(digits).replace(".", ",");
  const rows = [190, 285, 380, 475];
  const cost = d3.scaleLinear().domain([0, 370]).range([410, 805]);
  const use = d3.scaleLinear().domain([7, 10]).range([905, 1185]);

  svg.append("style").text(document.getElementById("font-css").textContent);
  svg.append("title").attr("id", "chart-title")
    .text("Costo calculado y consumo posterior de cuatro políticas de descuento");
  svg.append("desc").attr("id", "chart-description")
    .text("Cuatro políticas en filas alineadas. Las barras muestran el costo analítico en miles de VND por hogar. Los puntos muestran el consumo posterior en metros cúbicos por hogar y mes. Líneas tenues alrededor de las estimaciones indican intervalos individuales de confianza del 95 por ciento.");
  svg.append("rect").attr("width", 1280).attr("height", 650).attr("fill", "#fff");
  const g = svg.append("g").attr("font-family", roman).attr("fill", ink);

  const headers = [
    { x: 410, title: "Costo calculado del subsidio", unit: "miles de VND por hogar" },
    { x: 905, title: "Consumo posterior", unit: "m³ por hogar y mes" },
  ];
  const h = g.selectAll(".header").data(headers).join("g")
    .attr("class", "header").attr("transform", d => `translate(${d.x},0)`);
  h.append("text").attr("y", 52).attr("font-size", 23).attr("font-weight", 700)
    .text(d => d.title);
  h.append("text").attr("y", 79).attr("font-size", 18).attr("fill", muted)
    .text(d => d.unit);

  g.append("line").attr("x1", 50).attr("x2", 1230).attr("y1", 109).attr("y2", 109)
    .attr("stroke", ink).attr("stroke-width", 1.4);
  g.selectAll(".divider").data([237.5, 332.5, 427.5, 522.5]).join("line")
    .attr("x1", 50).attr("x2", 1230)
    .attr("y1", d => d).attr("y2", d => d)
    .attr("stroke", grid).attr("stroke-width", 1);

  g.selectAll(".cost-grid").data([0, 100, 200, 300]).join("line")
    .attr("x1", d => cost(d)).attr("x2", d => cost(d))
    .attr("y1", 134).attr("y2", 537)
    .attr("stroke", grid).attr("stroke-width", 1);
  g.selectAll(".use-grid").data([7, 8, 9, 10]).join("line")
    .attr("x1", d => use(d)).attr("x2", d => use(d))
    .attr("y1", 134).attr("y2", 537)
    .attr("stroke", grid).attr("stroke-width", 1);

  const budgetX = cost(data.budget);
  g.append("line").attr("x1", budgetX).attr("x2", budgetX)
    .attr("y1", 134).attr("y2", 537)
    .attr("stroke", "#485963").attr("stroke-width", 1.4).attr("stroke-dasharray", "4 5");
  g.append("text").attr("x", budgetX + 8).attr("y", 142)
    .attr("font-size", 14).attr("fill", muted).text("presupuesto");

  const row = g.selectAll(".policy").data(data.policies).join("g")
    .attr("class", "policy").attr("transform", (d, i) => `translate(0,${rows[i]})`)
    .attr("tabindex", 0).attr("role", "group")
    .attr("aria-label", d => `${d.label}: costo ${fmt(d.cost, 1)} mil VND por hogar; consumo ${fmt(d.use, 2)} metros cúbicos por hogar y mes`)
    .style("cursor", "pointer");
  row.append("rect").attr("x", 50).attr("y", -42).attr("width", 1180).attr("height", 85)
    .attr("fill", "transparent");
  row.append("rect").attr("x", 50).attr("y", -12).attr("width", 5).attr("height", 24)
    .attr("fill", d => d.color);
  row.append("text").attr("x", 68).attr("y", 8).attr("font-size", 21)
    .attr("font-weight", d => d.id === "selected" ? 700 : 400)
    .text(d => d.label);

  row.filter(d => d.cost > 0).append("rect")
    .attr("x", cost(0)).attr("y", -14)
    .attr("width", d => cost(d.cost) - cost(0)).attr("height", 28)
    .attr("fill", d => d.color).attr("fill-opacity", 0.86);
  row.append("line")
    .attr("x1", d => cost(d.cost_ci[0])).attr("x2", d => cost(d.cost_ci[1]))
    .attr("y1", -23).attr("y2", -23)
    .attr("stroke", ink).attr("stroke-width", 2).attr("stroke-opacity", 0.8);
  row.filter(d => d.cost > 0).selectAll(".cost-cap")
    .data(d => d.cost_ci.map(v => ({ value: v, policy: d }))).join("line")
    .attr("class", "cost-cap")
    .attr("x1", d => cost(d.value)).attr("x2", d => cost(d.value))
    .attr("y1", -28).attr("y2", -18).attr("stroke", ink)
    .attr("stroke-width", 2).attr("stroke-opacity", 0.8);
  row.append("text")
    .attr("x", d => cost(Math.max(d.cost, d.cost_ci[1])) + 12)
    .attr("y", 7).attr("font-size", 20)
    .attr("font-weight", 700).attr("fill", d => d.color)
    .text(d => fmt(d.cost, 1));

  row.append("line")
    .attr("x1", d => use(d.use_ci[0])).attr("x2", d => use(d.use_ci[1]))
    .attr("y1", 0).attr("y2", 0)
    .attr("stroke", d => d.color).attr("stroke-width", 7)
    .attr("stroke-opacity", 0.26).attr("stroke-linecap", "round");
  row.append("circle")
    .attr("cx", d => use(d.use)).attr("cy", 0).attr("r", 7.5)
    .attr("fill", d => d.color).attr("stroke", "#fff").attr("stroke-width", 2);
  row.append("text")
    .attr("x", 1210).attr("y", 7).attr("font-size", 20)
    .attr("text-anchor", "end").attr("font-weight", 700)
    .attr("fill", d => d.color).text(d => fmt(d.use, 2));

  const costAxis = g.append("g").attr("transform", "translate(0,553)")
    .call(d3.axisBottom(cost).tickValues([0, 100, 200, 300]).tickSize(5).tickPadding(9));
  const useAxis = g.append("g").attr("transform", "translate(0,553)")
    .call(d3.axisBottom(use).tickValues([7, 8, 9, 10]).tickSize(5).tickPadding(9)
      .tickFormat(d => fmt(d, 1)));
  [costAxis, useAxis].forEach(axis => {
    axis.selectAll("text").attr("font-family", roman).attr("font-size", 16).attr("fill", muted);
    axis.selectAll("line, path").attr("stroke", "#778892");
  });

  const legend = g.append("g").attr("transform", "translate(50,614)");
  legend.append("line").attr("x1", 0).attr("x2", 42).attr("y1", 0).attr("y2", 0)
    .attr("stroke", "#2879ac").attr("stroke-width", 7).attr("stroke-opacity", 0.28)
    .attr("stroke-linecap", "round");
  legend.append("circle").attr("cx", 21).attr("cy", 0).attr("r", 6).attr("fill", "#2879ac");
  legend.append("text").attr("x", 56).attr("y", 6).attr("font-size", 16).attr("fill", muted)
    .text("Punto: estimación · línea: IC individual del 95 %");
  g.append("text").attr("x", 1230).attr("y", 620).attr("font-size", 16)
    .attr("fill", muted).attr("text-anchor", "end")
    .text(`${data.n} hogares de evaluación`);

  function showTooltip(event, d) {
    tooltip.html(
      `<strong style="color:${d.color}">${d.label}</strong>` +
      `<div>Costo: ${fmt(d.cost, 1)} mil VND/hogar<br><small>IC 95 %: ${fmt(d.cost_ci[0], 1)} a ${fmt(d.cost_ci[1], 1)}</small></div>` +
      `<div>Consumo: ${fmt(d.use, 2)} m³/hogar/mes<br><small>IC 95 %: ${fmt(d.use_ci[0], 2)} a ${fmt(d.use_ci[1], 2)}</small></div>`
    ).style("visibility", "visible");
    const rect = tooltip.node().getBoundingClientRect();
    tooltip.style("left", `${Math.min(window.innerWidth - rect.width - 10, Math.max(10, event.clientX + 15))}px`)
      .style("top", `${Math.min(window.innerHeight - rect.height - 10, Math.max(10, event.clientY + 15))}px`);
  }
  row.on("pointerenter pointermove", showTooltip)
    .on("pointerleave blur", () => tooltip.style("visibility", "hidden"))
    .on("focus", function (event, d) {
      const rect = this.getBoundingClientRect();
      showTooltip({ clientX: rect.left + rect.width / 2, clientY: rect.top + rect.height / 2 }, d);
    });

  window.getPolicyComparisonSvg = () => {
    const node = document.getElementById("chart").cloneNode(true);
    node.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    return `<?xml version="1.0" encoding="UTF-8"?>\n${new XMLSerializer().serializeToString(node)}`;
  };
  window.__chartReady = true;
})();
