/* D3 renders frozen aggregate estimates. No economic model runs here. */
(() => {
  "use strict";

  const data = JSON.parse(document.getElementById("chart-data").textContent);
  const svg = d3.select("#chart");
  const tooltip = d3.select("#tooltip");
  const ink = "#1e2931";
  const muted = "#61717b";
  const grid = "#e0e5e4";
  const roman = '"Latin Modern Roman", Georgia, serif';
  const format = (n, digits = 1) => Number(n).toFixed(digits).replace(".", ",");
  const plot = { left: 125, right: 1195, top: 135, bottom: 590 };
  const x = d3.scaleLinear().domain([-15, 370]).range([plot.left, plot.right]);
  const y = d3.scaleLinear().domain([7, 10.25]).range([plot.bottom, plot.top]);

  svg.append("style").text(document.getElementById("font-css").textContent);
  svg.append("title").attr("id", "chart-title")
    .text("Costo calculado del subsidio y consumo posterior, por política");
  svg.append("desc").attr("id", "chart-description")
    .text("Cuatro políticas evaluadas en 446 hogares. La regla personalizada tiene un costo calculado menor que el descuento moderado universal. Su diferencia estimada de consumo es positiva, pero su intervalo de confianza incluye cero. Las cruces muestran intervalos marginales individuales del 95 por ciento.");
  svg.append("rect").attr("width", 1280).attr("height", 700).attr("fill", "#fff");
  const chart = svg.append("g").attr("font-family", roman).attr("fill", ink);

  chart.append("text").attr("x", plot.left).attr("y", 77)
    .attr("font-size", 19)
    .text("↑ Consumo posterior (m³/hogar/mes)");

  const legend = chart.append("g").attr("transform", "translate(1045,69)");
  legend.append("line").attr("x1", 0).attr("x2", 29).attr("y1", 5).attr("y2", 5)
    .attr("stroke", "#647984").attr("stroke-width", 2);
  legend.append("line").attr("x1", 14.5).attr("x2", 14.5).attr("y1", -8).attr("y2", 18)
    .attr("stroke", "#647984").attr("stroke-width", 2);
  legend.append("circle").attr("cx", 14.5).attr("cy", 5).attr("r", 4.5)
    .attr("fill", "#2677A7").attr("stroke", "#fff").attr("stroke-width", 1.5);
  legend.append("text").attr("x", 39).attr("y", 10)
    .attr("font-size", 16).attr("fill", muted).text("IC 95 %");

  chart.selectAll(".horizontal-grid").data([7, 8, 9, 10]).join("line")
    .attr("x1", plot.left).attr("x2", plot.right)
    .attr("y1", d => y(d)).attr("y2", d => y(d))
    .attr("stroke", grid).attr("stroke-width", 1);
  chart.selectAll(".vertical-grid").data([0, 100, 200, 300]).join("line")
    .attr("x1", d => x(d)).attr("x2", d => x(d))
    .attr("y1", plot.top).attr("y2", plot.bottom)
    .attr("stroke", grid).attr("stroke-width", 1);

  const budgetX = x(data.budget);
  chart.append("line").attr("x1", budgetX).attr("x2", budgetX)
    .attr("y1", plot.top).attr("y2", plot.bottom)
    .attr("stroke", "#6d7880").attr("stroke-width", 1.5)
    .attr("stroke-dasharray", "5 5");
  chart.append("text").attr("x", budgetX + 8).attr("y", 128)
    .attr("font-size", 14).attr("fill", muted)
    .text("Presupuesto: " + format(data.budget, 1));

  const xAxis = d3.axisBottom(x).tickValues(d3.range(0, 351, 50))
    .tickSize(5).tickPadding(11).tickFormat(d => String(d));
  const yAxis = d3.axisLeft(y).tickValues([7, 8, 9, 10])
    .tickSize(0).tickPadding(13).tickFormat(d => format(d, 0));
  const xGroup = chart.append("g").attr("transform", `translate(0,${plot.bottom})`)
    .call(xAxis);
  const yGroup = chart.append("g").attr("transform", `translate(${plot.left},0)`)
    .call(yAxis);
  xGroup.selectAll(".tick text").attr("font-family", roman).attr("font-size", 17).attr("fill", muted);
  yGroup.selectAll(".tick text").attr("font-family", roman).attr("font-size", 17).attr("fill", muted);
  xGroup.selectAll(".tick line").attr("stroke", "#89969b");
  yGroup.selectAll(".tick line").remove();
  xGroup.select(".domain").attr("stroke", "#697a82");
  yGroup.select(".domain").remove();

  chart.append("text").attr("x", (plot.left + plot.right) / 2).attr("y", 655)
    .attr("text-anchor", "middle").attr("font-size", 19)
    .text("Costo analítico del subsidio (miles de VND/hogar) →");

  const labels = {
    selected: { dx: 18, dy: -17, anchor: "start" },
    uniform_2: { dx: 20, dy: 30, anchor: "start" },
    uniform_3: { dx: -20, dy: -16, anchor: "end" },
    uniform_1: { dx: -20, dy: -16, anchor: "end" },
  };

  const points = chart.selectAll(".policy").data(data.policies).join("g")
    .attr("class", "policy")
    .attr("tabindex", 0)
    .attr("role", "button")
    .attr("aria-label", d => `${d.label}: costo ${format(d.cost, 1)} mil VND por hogar; consumo ${format(d.use, 2)} metros cúbicos por hogar y mes`)
    .style("cursor", "pointer");

  const uncertainty = points.append("g").attr("class", "uncertainty");
  uncertainty.append("line")
    .attr("x1", d => x(d.cost_ci[0])).attr("x2", d => x(d.cost_ci[1]))
    .attr("y1", d => y(d.use)).attr("y2", d => y(d.use))
    .attr("stroke", d => d.color).attr("stroke-width", 2.4).attr("stroke-opacity", 0.65);
  uncertainty.selectAll(".cost-cap").data(d => d.cost_ci.map(v => ({ policy: d, value: v })))
    .join("line").attr("class", "cost-cap")
    .attr("x1", d => x(d.value)).attr("x2", d => x(d.value))
    .attr("y1", d => y(d.policy.use) - 6).attr("y2", d => y(d.policy.use) + 6)
    .attr("stroke", d => d.policy.color).attr("stroke-width", 2)
    .attr("stroke-opacity", 0.65);
  uncertainty.append("line")
    .attr("x1", d => x(d.cost)).attr("x2", d => x(d.cost))
    .attr("y1", d => y(d.use_ci[0])).attr("y2", d => y(d.use_ci[1]))
    .attr("stroke", d => d.color).attr("stroke-width", 2.4).attr("stroke-opacity", 0.65);
  uncertainty.selectAll(".use-cap").data(d => d.use_ci.map(v => ({ policy: d, value: v })))
    .join("line").attr("class", "use-cap")
    .attr("x1", d => x(d.policy.cost) - 6).attr("x2", d => x(d.policy.cost) + 6)
    .attr("y1", d => y(d.value)).attr("y2", d => y(d.value))
    .attr("stroke", d => d.policy.color).attr("stroke-width", 2)
    .attr("stroke-opacity", 0.65);

  points.append("circle").attr("class", "marker")
    .attr("cx", d => x(d.cost)).attr("cy", d => y(d.use))
    .attr("r", d => d.id === "selected" ? 10 : 8.5)
    .attr("fill", d => d.color).attr("stroke", "#fff").attr("stroke-width", 2.5);
  points.each(function (d) {
    const pos = labels[d.id];
    const label = d3.select(this).append("text")
      .attr("x", x(d.cost) + pos.dx).attr("y", y(d.use) + pos.dy)
      .attr("text-anchor", pos.anchor).attr("font-size", 18)
      .attr("font-weight", 700).attr("fill", d.color);
    label.text(d.label);
  });

  let pinnedId = null;
  function tooltipHtml(d) {
    return `<strong style="color:${d.color}">${d.label}</strong>` +
      `<div class="row">Consumo posterior: <strong>${format(d.use, 2)} m³</strong><br><span class="muted">IC 95 %: ${format(d.use_ci[0], 2)} a ${format(d.use_ci[1], 2)} m³ por hogar y mes</span></div>` +
      `<div class="row">Subsidio calculado: <strong>${format(d.cost, 1)} mil VND</strong><br><span class="muted">IC 95 %: ${format(d.cost_ci[0], 1)} a ${format(d.cost_ci[1], 1)} mil VND por hogar</span></div>`;
  }
  function placeTooltip(event, d) {
    tooltip.html(tooltipHtml(d)).style("visibility", "visible");
    const width = 275;
    const height = tooltip.node().getBoundingClientRect().height;
    const left = Math.min(window.innerWidth - width - 10, Math.max(10, event.clientX + 18));
    const top = Math.min(window.innerHeight - height - 10, Math.max(10, event.clientY + 18));
    tooltip.style("left", `${left}px`).style("top", `${top}px`);
  }
  function focusPosition(node, d) {
    const bounds = node.querySelector(".marker").getBoundingClientRect();
    placeTooltip({ clientX: bounds.left + bounds.width / 2, clientY: bounds.top + bounds.height / 2 }, d);
  }
  points.on("pointerenter", function (event, d) {
    if (pinnedId === null) placeTooltip(event, d);
  }).on("pointermove", function (event, d) {
    if (pinnedId === null) placeTooltip(event, d);
  }).on("pointerleave", function () {
    if (pinnedId === null) tooltip.style("visibility", "hidden");
  }).on("click", function (event, d) {
    pinnedId = pinnedId === d.id ? null : d.id;
    if (pinnedId === null) tooltip.style("visibility", "hidden");
    else placeTooltip(event, d);
  }).on("focus", function (event, d) {
    if (pinnedId === null) focusPosition(this, d);
  }).on("blur", function () {
    if (pinnedId === null) tooltip.style("visibility", "hidden");
  }).on("keydown", function (event, d) {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      pinnedId = pinnedId === d.id ? null : d.id;
      if (pinnedId === null) tooltip.style("visibility", "hidden");
      else focusPosition(this, d);
    }
  });

  function getSvgString() {
    const node = document.getElementById("chart").cloneNode(true);
    node.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    return `<?xml version="1.0" encoding="UTF-8"?>\n${new XMLSerializer().serializeToString(node)}`;
  }
  window.getCostConsumptionSvg = getSvgString;
  window.__chartReady = true;
})();
