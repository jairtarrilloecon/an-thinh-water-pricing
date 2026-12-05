"""Plot heldout policy values and costs from aggregates only."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "outputs" / "evaluation_results.json"
TARGET = ROOT / "outputs" / "fig_evaluation_policy.png"


def main() -> None:
    data = json.loads(SOURCE.read_text())
    names = ["selected", "uniform_2", "uniform_3", "uniform_1"]
    labels = ["Regla (2, 3, 2)", "Descuento moderado para todos",
              "Sin descuento para todos", "Descuento intenso para todos*"]
    positions = np.array([3, 2, 1, 0])
    colors = ["#4c2c1f", "#aa765b", "#89817b", "#bab2ab"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.5), dpi=180, sharey=True)
    fig.patch.set_facecolor("#fbfaf8")
    for ax in axes:
        ax.set_facecolor("#fbfaf8")
        ax.grid(axis="x", color="#e8e2dc", linewidth=.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, colors="#39332e", pad=8)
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
        ax.set_title(heading, fontsize=12, color="#292421", loc="left", pad=15)
    axes[0].set_yticks(positions, labels)
    axes[1].tick_params(axis="y", labelleft=False)
    axes[0].set_xlim(6.8, 10.0)
    axes[1].set_xlim(-15, 380)
    axes[1].axvline(data["development_reference_budget_vnd_per_household"]["estimate"] / 1000,
                    color="#8b624c", linestyle="--", linewidth=1.1)
    axes[1].text(.99, .98, "Presupuesto de referencia: 133 mil VND/hogar",
                 transform=axes[1].transAxes, ha="right", va="top", fontsize=8.5, color="#745d50")
    fig.text(.04, .96, "La regla ahorra, pero su ventaja de consumo no está demostrada",
             fontsize=16, weight="bold", color="#292421")
    fig.text(.04, .895, "446 hogares reservados · puntos AIPW e intervalos individuales del 95 %",
             fontsize=10, color="#665d55")
    fig.text(.04, .035, "* La uniforme 1 no pasó el filtro presupuestario en desarrollo. El costo es calculado, no un pago observado.",
             fontsize=8.6, color="#665d55")
    fig.subplots_adjust(left=.26, right=.97, top=.78, bottom=.15, wspace=.10)
    TARGET.parent.mkdir(exist_ok=True)
    fig.savefig(TARGET, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    main()
