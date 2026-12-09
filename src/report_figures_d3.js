/* Article figures: D3 only draws the verified calendar and frozen estimates. */
(() => {
  "use strict";
  const data = JSON.parse(document.getElementById("chart-data").textContent);
  const fonts = document.getElementById("font-css").textContent;
  const roman = '"Latin Modern Roman", Georgia, serif';
  const ink = "#203039", muted = "#5f7079", grid = "#d7e0e3";
  const red = "#ca5541", blue = "#287ca9", teal = "#168575";
  const fmt = (n, digits = 2) => d3.format(`.${digits}f`)(n).replace(".", ",");

  function base(id, width, height, title, description) {
    const svg = d3.select(`#${id}`);
    svg.append("style").text(fonts);
    svg.append("title").text(title);
    svg.append("desc").text(description);
    svg.append("rect").attr("width", width).attr("height", height).attr("fill", "#fff");
    return svg.append("g").attr("font-family", roman).attr("fill", ink);
  }

  // Price schedules are the three treatment arms audited in the report.
  {
    const g = base("price_calendar", 1280, 390,
      "Calendario de precios relativos en los tres grupos",
      "En 2016 el grupo uno pagó 50 y luego 25 por ciento de la tarifa; el grupo dos, 100 y luego 50; el grupo tres, 100 todo el año. De enero a mayo de 2017 todos pagaron 100 por ciento.");
    const x = d3.scaleLinear().domain([0, 17]).range([350, 1215]);
    const rows = [100, 190, 280];
    const groups = [
      { name: "Descuento intenso", rates: [50, 25, 100] },
      { name: "Descuento moderado", rates: [100, 50, 100] },
      { name: "Sin descuento", rates: [100, 100, 100] },
    ];
    const tint = { 25: "#ca5541", 50: "#65a9c4", 100: "#e3e9eb" };
    g.append("text").attr("x", 350).attr("y", 38).attr("font-size", 24).attr("font-weight", 700)
      .text("2016 · periodo de descuentos");
    g.append("text").attr("x", x(12) + 16).attr("y", 38).attr("font-size", 24)
      .attr("font-weight", 700).text("2017 · resultado");
    g.selectAll(".period").data([0, 6, 12, 17]).join("line")
      .attr("x1", d => x(d)).attr("x2", d => x(d))
      .attr("y1", 65).attr("y2", 325)
      .attr("stroke", d => d === 12 ? ink : grid)
      .attr("stroke-width", d => d === 12 ? 2 : 1)
      .attr("stroke-dasharray", d => d === 12 ? "6 5" : null);
    groups.forEach((group, i) => {
      const y = rows[i];
      g.append("text").attr("x", 322).attr("y", y + 37).attr("text-anchor", "end")
        .attr("font-size", 26).text(group.name);
      [0, 6, 12].forEach((start, j) => {
        const end = [6, 12, 17][j], rate = group.rates[j];
        g.append("rect").attr("x", x(start) + 2).attr("y", y)
          .attr("width", x(end) - x(start) - 4).attr("height", 56)
          .attr("fill", tint[rate]);
        g.append("text").attr("x", (x(start) + x(end)) / 2).attr("y", y + 37)
          .attr("text-anchor", "middle").attr("font-size", 25)
          .attr("font-weight", 700).attr("fill", rate === 25 ? "#fff" : ink)
          .text(`${rate} %`);
      });
    });
    const labels = [{ v: 0, t: "ene 2016" }, { v: 6, t: "jul 2016" },
      { v: 12, t: "ene 2017" }, { v: 17, t: "may 2017" }];
    g.selectAll(".month-label").data(labels).join("text")
      .attr("x", d => x(d.v)).attr("y", 365).attr("font-size", 22).attr("fill", muted)
      .attr("text-anchor", d => d.v === 0 ? "start" : d.v === 17 ? "end" : "middle")
      .text(d => d.t);
  }

  // Counts describe the held-out households; assignment comes from the frozen rule (2,3,2).
  {
    const g = base("rule_assignment", 1280, 365,
      "Asignación de la regla por segmento de consumo previo",
      "De 446 hogares reservados, 181 con uso previo bajo reciben el descuento moderado; 215 con uso previo alto no reciben descuento; 50 sin historial comparable reciben el descuento moderado.");
    const x = d3.scaleLinear().domain([0, 230]).range([455, 1120]);
    const ys = [80, 170, 260];
    g.append("text").attr("x", 455).attr("y", 35).attr("font-size", 23)
      .attr("font-weight", 700).text("Hogares de evaluación");
    g.selectAll(".tick").data([0, 50, 100, 150, 200]).join("line")
      .attr("x1", d => x(d)).attr("x2", d => x(d))
      .attr("y1", 60).attr("y2", 318).attr("stroke", grid);
    data.segments.forEach((d, i) => {
      const y = ys[i], color = d.arm === 2 ? blue : teal;
      g.append("text").attr("x", 420).attr("y", y + 34).attr("text-anchor", "end")
        .attr("font-size", 26).text(d.label);
      g.append("rect").attr("x", x(0)).attr("y", y)
        .attr("width", x(d.count) - x(0)).attr("height", 48).attr("fill", color);
      g.append("text").attr("x", x(d.count) + 13).attr("y", y + 32)
        .attr("font-size", 25).attr("font-weight", 700).attr("fill", color).text(d.count);
      g.append("text").attr("x", x(0) + 13).attr("y", y + 32)
        .attr("font-size", 22).attr("fill", "#fff")
        .text(d.arm === 2 ? "Moderado" : "Sin descuento");
    });
    g.selectAll(".tick-label").data([0, 50, 100, 150, 200]).join("text")
      .attr("x", d => x(d)).attr("y", 350).attr("text-anchor", "middle")
      .attr("font-size", 20).attr("fill", muted).text(d => d);
  }

  // The confidence intervals belong to paired differences, not to policy values.
  {
    const g = base("paired_differences", 1280, 380,
      "Diferencia estimada de consumo posterior de la regla personalizada",
      "Frente al descuento moderado, la diferencia es más 0 coma 47 metros cúbicos por hogar y mes, con intervalo individual de confianza del 95 por ciento de menos 0 coma 33 a más 1 coma 26. Frente a ningún descuento es más 0 coma 36, con intervalo de menos 0 coma 21 a más 0 coma 95. Ambos intervalos cruzan cero.");
    const x = d3.scaleLinear().domain([-0.7, 1.5]).range([485, 1130]);
    const ys = [115, 235];
    g.append("text").attr("x", 485).attr("y", 32).attr("font-size", 22)
      .attr("font-weight", 700).text("Regla personalizada menos comparador · m³ por hogar y mes");
    g.selectAll(".grid").data([-0.5, 0, 0.5, 1, 1.5]).join("line")
      .attr("x1", d => x(d)).attr("x2", d => x(d))
      .attr("y1", 68).attr("y2", 300)
      .attr("stroke", d => d === 0 ? ink : grid)
      .attr("stroke-width", d => d === 0 ? 2 : 1)
      .attr("stroke-dasharray", d => d === 0 ? "6 5" : null);
    data.differences.forEach((d, i) => {
      const y = ys[i], color = d.primary ? red : blue;
      g.append("text").attr("x", 450).attr("y", y + 9).attr("text-anchor", "end")
        .attr("font-size", 25).attr("font-weight", d.primary ? 700 : 400)
        .text(d.label);
      g.append("line").attr("x1", x(d.ci[0])).attr("x2", x(d.ci[1]))
        .attr("y1", y).attr("y2", y).attr("stroke", color).attr("stroke-width", 6);
      for (const endpoint of d.ci) {
        g.append("line").attr("x1", x(endpoint)).attr("x2", x(endpoint))
          .attr("y1", y - 13).attr("y2", y + 13).attr("stroke", color).attr("stroke-width", 3);
      }
      g.append("circle").attr("cx", x(d.estimate)).attr("cy", y).attr("r", 10)
        .attr("fill", color).attr("stroke", "white").attr("stroke-width", 2);
      g.append("text").attr("x", x(d.ci[1]) + 15).attr("y", y - 15)
        .attr("font-size", 24).attr("font-weight", 700).attr("fill", color)
        .text(`+${fmt(d.estimate)}`);
    });
    g.selectAll(".axis-label").data([-0.5, 0, 0.5, 1, 1.5]).join("text")
      .attr("x", d => x(d)).attr("y", 334).attr("text-anchor", "middle")
      .attr("font-size", 21).attr("fill", muted).text(d => fmt(d, 1));
    g.append("text").attr("x", 1130).attr("y", 370).attr("text-anchor", "end")
      .attr("font-size", 20).attr("fill", muted).text("Línea: IC individual del 95 %");
  }

  window.getReportSvg = id => {
    const node = document.getElementById(id).cloneNode(true);
    node.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    return `<?xml version="1.0" encoding="UTF-8"?>\n${new XMLSerializer().serializeToString(node)}`;
  };
  window.__reportFiguresReady = true;
})();
