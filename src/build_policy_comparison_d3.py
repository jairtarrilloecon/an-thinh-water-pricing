"""Build a chart-only D3 comparison from the frozen evaluation results."""

from __future__ import annotations

import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "outputs" / "evaluation_results.json"
DESTINATION = ROOT / "outputs" / "fig_policy_comparison_d3.html"


def policy(result: dict, key: str, label: str, color: str) -> dict:
    entry = result["policies"][key]
    return {
        "id": key,
        "label": label,
        "color": color,
        "cost": entry["cost_vnd_per_household_2016"]["estimate"] / 1000,
        "cost_ci": [
            value / 1000
            for value in entry["cost_vnd_per_household_2016"]["ci95_individual"]
        ],
        "use": entry["outcome_m3_per_month"]["estimate"],
        "use_ci": entry["outcome_m3_per_month"]["ci95_individual"],
    }


def build() -> Path:
    result = json.loads(SOURCE.read_text(encoding="utf-8"))
    data = {
        "n": result["n_evaluation"],
        "budget": result["development_reference_budget_vnd_per_household"]["estimate"] / 1000,
        "policies": [
            policy(result, "selected", "Regla personalizada", "#d54a3c"),
            policy(result, "uniform_2", "Descuento moderado", "#2879ac"),
            policy(result, "uniform_3", "Sin descuento", "#168a78"),
            policy(result, "uniform_1", "Descuento intenso", "#b67820"),
        ],
    }
    font_dir = ROOT / "assets" / "fonts"
    faces = []
    for weight, filename in ((400, "lmroman10-regular.otf"), (700, "lmroman10-bold.otf")):
        encoded = base64.b64encode((font_dir / filename).read_bytes()).decode("ascii")
        faces.append(
            f'@font-face{{font-family:"Latin Modern Roman";font-style:normal;'
            f'font-weight:{weight};src:url("data:font/otf;base64,{encoded}") '
            'format("opentype");}}'
        )
    html = (ROOT / "src" / "policy_comparison_d3.template.html").read_text(encoding="utf-8")
    replacements = {
        "__FONT_CSS__": "\n".join(faces),
        "__CHART_DATA__": json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"),
        "__D3_BUNDLE__": (ROOT / "assets" / "js" / "d3.v7.9.2.min.js").read_text(encoding="utf-8"),
        "__CHART_JS__": (ROOT / "src" / "policy_comparison_d3.js").read_text(encoding="utf-8"),
    }
    for marker, content in replacements.items():
        if marker not in html:
            raise ValueError(f"Missing template marker: {marker}")
        html = html.replace(marker, content)
    DESTINATION.write_text(html, encoding="utf-8")
    return DESTINATION


if __name__ == "__main__":
    print(build())
