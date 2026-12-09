"""Build one self-contained D3 chart from the frozen aggregate evaluation results.

This reads published estimates only. It does not rerun the economic analysis.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "outputs" / "evaluation_results.json"
DESTINATION = ROOT / "outputs" / "fig_cost_consumption_d3.html"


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
    comparison = result["comparisons_to_feasible_uniforms"]["uniform_2"]
    chart_data = {
        "n": result["n_evaluation"],
        "source": result["source"],
        "budget": result["development_reference_budget_vnd_per_household"]["estimate"]
        / 1000,
        "policies": [
            policy(result, "selected", "Regla personalizada", "#DC503E"),
            policy(result, "uniform_2", "Descuento moderado", "#2677A7"),
            policy(result, "uniform_3", "Sin descuento", "#168878"),
            policy(result, "uniform_1", "Descuento intenso", "#B6812C"),
        ],
        "main_comparison": {
            "cost_difference": comparison["cost_difference_vnd_per_household"][
                "estimate"
            ]
            / 1000,
            "cost_difference_ci": [
                value / 1000
                for value in comparison["cost_difference_vnd_per_household"][
                    "ci95_individual"
                ]
            ],
            "use_difference": comparison["outcome_difference_m3_per_month"][
                "estimate"
            ],
            "use_difference_ci": comparison["outcome_difference_m3_per_month"][
                "ci95_individual"
            ],
        },
    }

    # Keep the main comparison tied to the frozen policy values, without
    # recomputing or replacing its bootstrap interval.
    selected, moderate = chart_data["policies"][:2]
    assert abs(
        selected["cost"] - moderate["cost"]
        - chart_data["main_comparison"]["cost_difference"]
    ) < 1e-9
    assert abs(
        selected["use"] - moderate["use"]
        - chart_data["main_comparison"]["use_difference"]
    ) < 1e-9

    font_dir = ROOT / "assets" / "fonts"
    faces = []
    for weight, filename in ((400, "lmroman10-regular.otf"), (700, "lmroman10-bold.otf")):
        encoded = base64.b64encode((font_dir / filename).read_bytes()).decode("ascii")
        faces.append(
            f'@font-face{{font-family:"Latin Modern Roman";font-style:normal;'
            f'font-weight:{weight};src:url("data:font/otf;base64,{encoded}") '
            'format("opentype");}}'
        )

    html = (ROOT / "src" / "cost_consumption_d3.template.html").read_text(
        encoding="utf-8"
    )
    replacements = {
        "__FONT_CSS__": "\n".join(faces),
        "__CHART_DATA__": json.dumps(chart_data, ensure_ascii=False).replace("<", "\\u003c"),
        "__D3_BUNDLE__": (ROOT / "assets" / "js" / "d3.v7.9.2.min.js").read_text(
            encoding="utf-8"
        ),
        "__CHART_JS__": (ROOT / "src" / "cost_consumption_d3.js").read_text(
            encoding="utf-8"
        ),
    }
    for marker, content in replacements.items():
        assert marker in html, marker
        html = html.replace(marker, content)
    DESTINATION.write_text(html, encoding="utf-8")
    return DESTINATION


if __name__ == "__main__":
    print(build())
