"""
Figure 3 of the paper: gap between each demonstrated gradiometer and the
reference sensitivity level at 0.1 Hz, with the ranges of Table A3.

Run calculations.py first (it writes results/table3_gaps.csv), then:
    python figure3.py

Output: results/Figure_3_gap.png
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))

# Row labels as printed in the figure, in the order of results/table3_gaps.csv.
LABELS = [
    "Superconducting gravity gradiometer\n(Moody et al., 2002)",
    "Laboratory atom gradiometer, rescaled\nto the reported 1.4 m baseline (McGuirk et al., 2002)",
    "Compact differential gravimeter,\nnoise floor (Janvier et al., 2022)",
    "Compact differential gravimeter,\n5 E at 100 s (Janvier et al., 2022)",
    "Field atom gradiometer, quantum\nprojection noise (Stray et al., 2022)",
    "Field atom gradiometer, field\nsensitivity (Stray et al., 2022)",
]
# Marker of each row: a measured spectrum, an indicative white-noise-equivalent
# value, or a noise floor that the instrument did not reach.
MARKERS = ["measured", "indicative", "indicative", "indicative", "floor", "indicative"]
INK, BLUE = "#222222", "#2a5caa"


def main():
    with open(os.path.join(HERE, "results", "table3_gaps.csv"), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == len(LABELS), "run calculations.py first"

    plt.rcParams.update({"font.family": "serif", "font.size": 9.5})
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    ys = list(range(len(rows)))[::-1]
    for y, r, kind in zip(ys, rows, MARKERS):
        c, lo, hi = float(r["gap_01"]), float(r["low_01"]), float(r["high_01"])
        ax.plot([lo, hi], [y, y], color=INK, lw=1.1, zorder=2, solid_capstyle="butt")
        if hi - lo > 0.05:
            for x in (lo, hi):
                ax.plot([x, x], [y - 0.12, y + 0.12], color=INK, lw=1.1, zorder=2)
        marker, face = {"measured": ("o", INK), "indicative": ("o", "white"), "floor": ("D", "white")}[kind]
        ax.plot(c, y, marker=marker, ms=5.5, mfc=face, mec=INK, mew=1.2, ls="none", zorder=3)
        ax.text(max(c, hi) + 0.18, y, f"{c:.1f}", va="center", ha="left", color=INK)

    ax.axvline(0, color=BLUE, lw=1.6, zorder=1)
    ax.text(0.12, ys[0] + 0.44, "Reference level\n10$^{-15}$ Hz$^{-1/2}$", color=BLUE, fontsize=8.5, va="top", ha="left")
    ax.set_yticks(ys)
    ax.set_yticklabels(LABELS, fontsize=8.5)
    ax.set_xlim(-0.4, 10.4)
    ax.set_ylim(-0.7, len(rows) - 0.4)
    ax.set_xticks(range(0, 11))
    ax.tick_params(axis="x", labelsize=8.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Gap above the reference level at 0.1 Hz (orders of magnitude)", fontsize=10.5)
    ax.xaxis.grid(True, color="#dddddd", lw=0.6)
    ax.set_axisbelow(True)
    for side in ("left", "top", "right"):
        ax.spines[side].set_visible(False)
    handles = [
        Line2D([], [], marker="o", ls="none", ms=5.5, mfc=INK, mec=INK, label="Measured noise spectrum"),
        Line2D([], [], marker="o", ls="none", ms=5.5, mfc="white", mec=INK, mew=1.2, label="Indicative (white-noise-equivalent)"),
        Line2D([], [], marker="D", ls="none", ms=5, mfc="white", mec=INK, mew=1.2, label="Noise floor, not reached"),
        Line2D([], [], color=INK, lw=1.1, label="Range (Table A3)"),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.03, 0.02), fontsize=8.5,
              frameon=True, facecolor="white", edgecolor="#cccccc", framealpha=1)
    out = os.path.join(HERE, "results", "Figure_3_gap.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    main()
