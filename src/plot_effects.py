"""Render the preregistered development contrasts from aggregate results only."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from src.chart_style import (ACCENT, BLUE, FAINT, GOLD, INK,
                             MUTED, PAPER, apply_chart_style)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "outputs" / "effects_development.json"
TARGET = ROOT / "outputs" / "fig_effects_development.png"


def main() -> None:
    data = json.loads(SOURCE.read_text())["primary"]["contrasts"]
    keys = ["1_minus_2", "1_minus_3", "2_minus_3"]
    labels = ["Descuento temprano − moderado", "Descuento temprano − sin descuento",
              "Descuento moderado − sin descuento"]
    estimates = np.array([data[key]["difference_m3_per_month"] for key in keys])
    lower = np.array([data[key]["ci95_individual"][0] for key in keys])
    upper = np.array([data[key]["ci95_individual"][1] for key in keys])
    positions = np.array([2, 1, 0])

    apply_chart_style()
    fig, ax = plt.subplots(figsize=(9.6, 4.9))
    fig.patch.set_facecolor(PAPER)
    ax.set_facecolor(PAPER)
    ax.axvline(0, color=INK, linewidth=1.2, linestyle="--", zorder=1)
    for y, value, lo, hi, color in zip(positions, estimates, lower, upper,
                                      [ACCENT, GOLD, BLUE], strict=True):
        ax.plot([lo, hi], [y, y], color=color, linewidth=3, solid_capstyle="round", zorder=2)
        ax.plot([lo, lo], [y - .08, y + .08], color=color, linewidth=1.4, zorder=2)
        ax.plot([hi, hi], [y - .08, y + .08], color=color, linewidth=1.4, zorder=2)
        ax.scatter(value, y, s=75, color=color, edgecolor="white", linewidth=1, zorder=3)
    ax.set_yticks(positions, labels)
    ax.set_xlim(-1.25, 1.3)
    ax.set_ylim(-.65, 2.65)
    ax.set_xticks([-1.0, -.5, 0, .5, 1.0])
    ax.grid(axis="x", color=FAINT, linewidth=.7)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", length=0, pad=9, colors=INK)
    ax.set_xlabel("Diferencia en consumo posterior (m³ por hogar y mes)", labelpad=14)
    fig.text(.12, .94, "Efectos de los calendarios de descuento", fontsize=17, weight="bold", color=INK)
    fig.text(.12, .885, "Enero–mayo de 2017 · 1 039 hogares de desarrollo", fontsize=10.5, color=MUTED)
    fig.text(.12, .045,
             "Puntos: diferencias estimadas. Líneas: intervalos individuales del 95 %. Los tres valores p ajustados con Holm = 1,000.",
             fontsize=8.4, color=MUTED)
    fig.subplots_adjust(left=.34, right=.96, top=.80, bottom=.21)
    TARGET.parent.mkdir(exist_ok=True)
    for suffix in ("png", "svg", "pdf"):
        fig.savefig(TARGET.with_suffix(f".{suffix}"), dpi=300,
                    facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    main()
