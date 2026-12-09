"""Shared typography and palette for all published figures.

The bundled Latin Modern Roman faces are the same family used by the LaTeX
report. They are distributed under the GUST Font License in assets/fonts.
"""

from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = ROOT / "assets" / "fonts"
INK = "#1C2830"
MUTED = "#5E6870"
FAINT = "#D9DAD6"
ACCENT = "#D75240"      # personalized rule
PALE = "#FBE9E3"
BLUE = "#357BA2"        # moderate discount
TEAL = "#258879"        # no discount
GOLD = "#B68127"        # intense discount
PAPER = "#FAF8F4"


def apply_chart_style() -> None:
    for name in ("lmroman10-regular.otf", "lmroman10-bold.otf"):
        font_manager.fontManager.addfont(str(FONT_DIR / name))
    mpl.rcParams.update({
        "font.family": "Latin Modern Roman",
        "font.size": 10,
        "text.color": INK,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
    })
