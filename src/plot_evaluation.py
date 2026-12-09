"""Plot heldout policy values and costs from aggregates only."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from src.chart_style import (ACCENT, BLUE, FAINT, GOLD, INK, MUTED,
                             PAPER, TEAL, apply_chart_style)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "outputs" / "evaluation_results.json"
TARGET = ROOT / "outputs" / "fig_evaluation_policy.png"


def main() -> None:
    data = json.loads(SOURCE.read_text())
    names = ["selected", "uniform_2", "uniform_3", "uniform_1"]
    labels = ["Regla (2, 3, 2)", "Descuento moderado para todos",
              "Sin descuento para todos", "Descuento intenso para todos*"]
    positions = np.array([3, 2, 1, 0])
    colors = [ACCENT, BLUE, TEAL, GOLD]
    apply_chart_style()
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 7.0), sharey=True)
    fig.patch.set_facecolor(PAPER)
    for ax in axes:
        ax.set_facecolor(PAPER)
        ax.grid(axis="x", color=FAINT, linewidth=.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, colors=INK, pad=8)
        ax.set_ylim(-.6, 3.6)
    fields = [("outcome_m3_per_month", "Uso posterior · m³ por hogar y mes"),
              ("cost_vnd_per_household_2016", "Subsidio analítico · miles de VND por hogar")]
    for ax, (field, heading) in zip(axes, fields, strict=True):
        factor = 1000 if field.startswith("cost") else 1
        for name, pos, color in zip(names, positions, colors, strict=True):
            info = data["policies"][name][field]
            value = info["estimate"] / factor
            low, high = [x / factor for x in info["ci95_individual"]]
            ax.plot([low, high], [pos, pos], color=color, lw=3, solid_capstyle="round")
            ax.scatter([value], [pos], s=74, c=[color], edgecolors="white", linewidths=1, zorder=3)
        ax.set_title(heading, fontsize=11.5, color=INK, loc="left", pad=20, weight="bold")
    axes[0].set_yticks(positions, labels)
    axes[1].tick_params(axis="y", labelleft=False)
    axes[0].set_xlim(6.8, 10.0)
    axes[1].set_xlim(-15, 380)
    budget = data["development_reference_budget_vnd_per_household"]["estimate"] / 1000
    axes[1].axvline(budget, color=INK, linestyle="--", linewidth=1.3)
    axes[1].text(.99, .99, f"Presupuesto: {budget:.0f} mil VND/hogar",
                 transform=axes[1].transAxes, ha="right", va="top", fontsize=8.8, color=MUTED)
    fig.text(.055, .94, "EVALUACIÓN  /  AN THINH, VIETNAM", fontsize=10,
             weight="bold", color=ACCENT)
    fig.text(.055, .885, "Una regla más barata; una ventaja de uso todavía incierta",
             fontsize=18, weight="bold", color=INK)
    fig.text(.055, .832, "446 hogares reservados · puntos AIPW e intervalos individuales del 95 %",
             fontsize=10, color=MUTED)
    diff = data["comparisons_to_feasible_uniforms"]["uniform_2"]["outcome_difference_m3_per_month"]
    lo, hi = diff["ci95_individual"]
    fig.text(.055, .095,
             f"LECTURA   Diferencia de uso frente al moderado: +{diff['estimate']:.2f} m³/mes; IC [{lo:.2f}; {hi:.2f}].",
             fontsize=10.5, color=INK)
    fig.text(.055, .05,
             "* La uniforme 1 no cumplió el presupuesto. Costos analíticos, no pagos observados. Fuente: Do y Jacoby (Zenodo, 2024).",
             fontsize=8.6, color=MUTED)
    fig.subplots_adjust(left=.30, right=.96, top=.73, bottom=.20, wspace=.16)
    TARGET.parent.mkdir(exist_ok=True)
    for suffix in ("png", "svg", "pdf"):
        fig.savefig(TARGET.with_suffix(f".{suffix}"), dpi=300,
                    facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    main()
