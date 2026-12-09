"""Check numerical coherence, with explicit tolerances and optional rerun comparison.

This script does not replace the exact SHA-256 check. It can compare a separate
rerun's aggregate JSON files using --candidate PATH, without copying raw data.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path
from xml.etree import ElementTree

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
JSON_FILES = (
    "audit_summary.json",
    "effects_development.json",
    "evaluation_results.json",
    "rule_frozen.json",
    "split_summary.json",
)
REL_TOL = 1e-9
ABS_TOL = 1e-6


def close(actual: float, expected: float, label: str) -> None:
    if not math.isclose(float(actual), float(expected), rel_tol=REL_TOL, abs_tol=ABS_TOL):
        raise AssertionError(f"{label}: {actual!r} != {expected!r}")


def check_csv(result: dict) -> int:
    with (OUT / "evaluation_chart_data.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 14:
        raise AssertionError(f"Expected 14 chart rows, found {len(rows)}")
    for row in rows:
        group, label, metric = row["category"], row["label"], row["metric"]
        if group == "policy":
            source = result["policies"][label]
            value = source["outcome_m3_per_month" if metric == "post_use" else "cost_vnd_per_household_2016"]
        elif group == "difference":
            source = result["comparisons_to_feasible_uniforms"][label.removeprefix("selected_minus_")]
            value = source["outcome_difference_m3_per_month" if metric == "post_use" else "cost_difference_vnd_per_household"]
        elif group == "budget":
            value = result["development_reference_budget_vnd_per_household"]
        elif group == "budget_gap":
            value = result["selected_cost_minus_development_budget_vnd"]
        else:
            raise AssertionError(f"Unknown chart category: {group}")
        for field, expected in (
            ("estimate", value["estimate"]),
            ("ci95_low", value["ci95_individual"][0]),
            ("ci95_high", value["ci95_individual"][1]),
        ):
            close(row[field], expected, f"CSV {label}/{metric}/{field}")
    return len(rows)


def embedded_data(filename: str) -> dict:
    html = (OUT / filename).read_text(encoding="utf-8")
    match = re.search(r'<script[^>]+id="chart-data"[^>]*>(.*?)</script>', html, re.S)
    if not match:
        raise AssertionError(f"No chart-data in {filename}")
    return json.loads(match.group(1))


def check_d3(result: dict) -> None:
    chart = embedded_data("fig_policy_comparison_d3.html")
    assert chart["n"] == result["n_evaluation"] == 446
    close(chart["budget"], result["development_reference_budget_vnd_per_household"]["estimate"] / 1000, "D3 budget")
    assert len(chart["policies"]) == 4
    for policy in chart["policies"]:
        source = result["policies"][policy["id"]]
        for measure, key, divisor in (
            ("cost", "cost_vnd_per_household_2016", 1000),
            ("use", "outcome_m3_per_month", 1),
        ):
            value = source[key]
            close(policy[measure], value["estimate"] / divisor, f"D3 {policy['id']}/{measure}")
            for index, (actual, expected) in enumerate(zip(policy[measure + "_ci"], value["ci95_individual"], strict=True)):
                close(actual, expected / divisor, f"D3 {policy['id']}/{measure}/ci{index}")
    report = embedded_data("fig_report_d3.html")
    assert report["n"] == 446
    assert [segment["count"] for segment in report["segments"]] == [181, 215, 50]
    for item, key in zip(report["differences"], ("uniform_2", "uniform_3"), strict=True):
        source = result["comparisons_to_feasible_uniforms"][key]["outcome_difference_m3_per_month"]
        close(item["estimate"], source["estimate"], f"D3 difference/{key}")
        for index, (actual, expected) in enumerate(zip(item["ci"], source["ci95_individual"], strict=True)):
            close(actual, expected, f"D3 difference/{key}/ci{index}")


def check_exported_labels(result: dict) -> None:
    svg = ElementTree.parse(OUT / "fig_policy_comparison_d3.svg").getroot()
    labels = " ".join("".join(node.itertext()) for node in svg.iter() if node.tag.endswith("text"))
    for key in ("selected", "uniform_2", "uniform_3", "uniform_1"):
        policy = result["policies"][key]
        cost = f"{policy['cost_vnd_per_household_2016']['estimate'] / 1000:.1f}".replace(".", ",")
        use = f"{policy['outcome_m3_per_month']['estimate']:.2f}".replace(".", ",")
        if cost not in labels or use not in labels:
            raise AssertionError(f"SVG labels for {key} differ from JSON")
    report_text = " ".join(page.extract_text() or "" for page in PdfReader(ROOT / "docs" / "informe.pdf").pages)
    difference = result["comparisons_to_feasible_uniforms"]["uniform_2"]
    use = f"{difference['outcome_difference_m3_per_month']['estimate']:.3f}".replace(".", ",")
    saving = f"{round(abs(difference['cost_difference_vnd_per_household']['estimate'])):,}".replace(",", " ")
    for displayed in (use, saving, str(result["n_evaluation"])):
        if displayed not in report_text:
            raise AssertionError(f"Report PDF lacks rounded result: {displayed}")


def compare_tree(reference: object, candidate: object, location: str = "root") -> int:
    """Count matching numeric leaves; integers and structure remain exact."""
    if isinstance(reference, dict):
        if not isinstance(candidate, dict) or reference.keys() != candidate.keys():
            raise AssertionError(f"Structure differs at {location}")
        return sum(compare_tree(value, candidate[key], f"{location}.{key}") for key, value in reference.items())
    if isinstance(reference, list):
        if not isinstance(candidate, list) or len(reference) != len(candidate):
            raise AssertionError(f"List differs at {location}")
        return sum(compare_tree(a, b, f"{location}[{i}]") for i, (a, b) in enumerate(zip(reference, candidate)))
    if isinstance(reference, bool) or isinstance(reference, int):
        if type(reference) is not type(candidate) or reference != candidate:
            raise AssertionError(f"Exact value differs at {location}")
        return int(isinstance(reference, int) and not isinstance(reference, bool))
    if isinstance(reference, float):
        close(candidate, reference, location)
        return 1
    if reference != candidate:
        raise AssertionError(f"Non-numeric value differs at {location}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, help="Root of an independent rerun to compare with included aggregate JSON")
    args = parser.parse_args()
    result = json.loads((OUT / "evaluation_results.json").read_text(encoding="utf-8"))
    rows = check_csv(result)
    check_d3(result)
    check_exported_labels(result)
    print(f"PASS: {rows} CSV rows, D3 data, SVG labels and PDF figures agree with aggregate JSON")
    if args.candidate is not None:
        other = args.candidate / "outputs"
        count = 0
        for name in JSON_FILES:
            reference = json.loads((OUT / name).read_text(encoding="utf-8"))
            candidate = json.loads((other / name).read_text(encoding="utf-8"))
            count += compare_tree(reference, candidate, name)
        print(f"PASS: independent rerun matches {len(JSON_FILES)} JSON files ({count} numeric leaves; rel={REL_TOL}, abs={ABS_TOL})")


if __name__ == "__main__":
    main()
