"""Render three article figures with D3 from frozen project results.

This script does not fit models, change estimates, or read household data.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

from export_policy_comparison_d3 import browser_executable


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
FIGURES = (
    ("price_calendar", 1280, 390),
    ("rule_assignment", 1280, 365),
    ("paired_differences", 1280, 380),
)


def chart_data() -> dict:
    result = json.loads((OUTPUTS / "evaluation_results.json").read_text(encoding="utf-8"))
    comparison = result["comparisons_to_feasible_uniforms"]
    return {
        "n": result["n_evaluation"],
        "segments": [
            {
                "label": "Uso previo bajo",
                "count": result["segment_counts_evaluation"]["low_prior_use"],
                "arm": 2,
            },
            {
                "label": "Uso previo alto",
                "count": result["segment_counts_evaluation"]["high_prior_use"],
                "arm": 3,
            },
            {
                "label": "Sin historial comparable",
                "count": result["segment_counts_evaluation"]["no_comparable_history"],
                "arm": 2,
            },
        ],
        "differences": [
            {
                "label": "Frente al descuento moderado",
                "estimate": comparison["uniform_2"]["outcome_difference_m3_per_month"]["estimate"],
                "ci": comparison["uniform_2"]["outcome_difference_m3_per_month"]["ci95_individual"],
                "primary": True,
            },
            {
                "label": "Frente a ningún descuento",
                "estimate": comparison["uniform_3"]["outcome_difference_m3_per_month"]["estimate"],
                "ci": comparison["uniform_3"]["outcome_difference_m3_per_month"]["ci95_individual"],
                "primary": False,
            },
        ],
    }


def build_html() -> Path:
    font_dir = ROOT / "assets" / "fonts"
    font_css = "\n".join(
        f'@font-face{{font-family:"Latin Modern Roman";font-weight:{weight};'
        f'src:url("data:font/otf;base64,{base64.b64encode((font_dir / file).read_bytes()).decode()}") '
        'format("opentype");}}'
        for weight, file in ((400, "lmroman10-regular.otf"), (700, "lmroman10-bold.otf"))
    )
    data = json.dumps(chart_data(), ensure_ascii=False).replace("<", "\\u003c")
    d3_bundle = (ROOT / "assets" / "js" / "d3.v7.9.2.min.js").read_text(encoding="utf-8")
    chart_js = (ROOT / "src" / "report_figures_d3.js").read_text(encoding="utf-8")
    figures_html = "\n".join(
        f'<svg id="{name}" viewBox="0 0 {width} {height}" role="img"></svg>'
        for name, width, height in FIGURES
    )
    html = f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Figuras del informe · An Thinh</title>
<style id="font-css">{font_css}</style>
<style>body{{margin:0;background:white;font-family:"Latin Modern Roman",Georgia,serif}}
svg{{display:block;width:min(100%,1280px);height:auto;margin:0 auto 24px;background:white}}</style></head>
<body>{figures_html}<script type="application/json" id="chart-data">{data}</script>
<script>{d3_bundle}</script><script>{chart_js}</script></body></html>'''
    path = OUTPUTS / "fig_report_d3.html"
    path.write_text(html, encoding="utf-8")
    return path


def export() -> None:
    from playwright.sync_api import sync_playwright

    html_path = build_html()
    with sync_playwright() as playwright:
        executable = browser_executable()
        browser = playwright.chromium.launch(headless=True, executable_path=executable)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 850}, device_scale_factor=2)
            page.goto(html_path.as_uri())
            page.wait_for_function("window.__reportFiguresReady === true")
            for name, width, height in FIGURES:
                stem = OUTPUTS / f"fig_{name}_d3"
                svg = page.evaluate("name => window.getReportSvg(name)", name)
                stem.with_suffix(".svg").write_text(svg, encoding="utf-8")
                page.locator(f"#{name}").screenshot(path=str(stem.with_suffix(".png")))
                # Put just this SVG on a blank page, with a vector PDF output.
                figure = browser.new_page(viewport={"width": width, "height": height})
                try:
                    figure.set_content(
                        '<html><head><style>'
                        'html,body{margin:0;width:100%;height:100%}svg{display:block}'
                        '</style></head><body>' + svg + '</body></html>'
                    )
                    figure.pdf(
                        path=str(stem.with_suffix(".pdf")),
                        width=f"{width}px", height=f"{height}px",
                        margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                        print_background=True,
                    )
                finally:
                    figure.close()
        finally:
            browser.close()


if __name__ == "__main__":
    export()
