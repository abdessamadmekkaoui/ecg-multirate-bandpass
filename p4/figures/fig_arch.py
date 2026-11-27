r"""
P4 Fig. 1 (2026-11-27): structure of the multirate band-pass core (codes\29_multirate_bpf\mr_int.py / hw\mr_bpf.vhd).
Backgrounds = sample rate (360 / 60 / 10 Hz). Top path = delay line + 150 Hz low-pass; bottom path = baseline estimate.
Box labels = the stage letters of the hardware job list (A, B, L, D, E, H, P). P4 palette: green = proposed.
    python fig_arch.py   -> fig_arch.pdf / .png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 7.5, "font.family": "serif", "font.serif": ["Times New Roman", "Times"],
                     "mathtext.fontset": "stix", "pdf.fonttype": 42})
BG = {"360": "#e8eef7", "60": "#e6f2e7", "10": "#f1e9f5"}      # light blue / light green / light violet
EDGE, GREEN = "0.25", "#2e7d32"


def box(ax, x, y, w, h, top, bot="", fc="white", ec=EDGE, lw=0.8):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01,rounding_size=0.05",
                                fc=fc, ec=ec, lw=lw, zorder=3))
    ax.text(x, y + (0.09 if bot else 0), top, ha="center", va="center", fontsize=7.5, weight="bold", zorder=4)
    if bot:
        ax.text(x, y - 0.13, bot, ha="center", va="center", fontsize=5.8, zorder=4)


def arrow(ax, p, q, **kw):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, lw=0.8, color=EDGE,
                                 shrinkA=0, shrinkB=0, zorder=2, **kw))


def main():
    fig, ax = plt.subplots(figsize=(3.5, 2.05))
    ax.set(xlim=(0, 7.0), ylim=(0, 4.1))
    ax.axis("off")
    # rate backgrounds
    ax.add_patch(plt.Rectangle((0.0, 2.35), 7.0, 1.6, fc=BG["360"], ec="none", zorder=0))
    ax.add_patch(plt.Rectangle((0.0, 0.05), 1.75, 2.2, fc=BG["360"], ec="none", zorder=0))
    ax.add_patch(plt.Rectangle((5.25, 0.05), 1.75, 2.2, fc=BG["360"], ec="none", zorder=0))
    ax.add_patch(plt.Rectangle((1.75, 0.05), 1.0, 2.2, fc=BG["60"], ec="none", zorder=0))
    ax.add_patch(plt.Rectangle((4.25, 0.05), 1.0, 2.2, fc=BG["60"], ec="none", zorder=0))
    ax.add_patch(plt.Rectangle((2.75, 0.05), 1.5, 2.2, fc=BG["10"], ec="none", zorder=0))
    for x, t in ((0.08, "360 Hz"), (1.83, "60 Hz"), (2.83, "10 Hz"), (4.33, "60 Hz"), (5.33, "360 Hz")):
        ax.text(x, 0.16, t, fontsize=6.3, color="0.35", style="italic")
    # top path
    ax.text(0.12, 3.15, "$x[n]$", fontsize=8, va="center")
    box(ax, 2.6, 3.15, 1.7, 0.62, "delay 578", "x history, 1 RAMB18")
    box(ax, 4.55, 3.15, 0.42, 0.42, "H", "")
    ax.text(4.55, 3.15, "", fontsize=8)
    box(ax, 5.85, 3.15, 1.2, 0.62, "P", "21-tap LP 150 Hz", fc="#eef6ee", ec=GREEN)
    ax.text(6.55, 3.75, "$y[n]$", fontsize=8, ha="center")
    arrow(ax, (0.55, 3.15), (1.75, 3.15))
    arrow(ax, (3.45, 3.15), (4.34, 3.15))
    arrow(ax, (4.76, 3.15), (5.25, 3.15))
    arrow(ax, (6.45, 3.15), (6.85, 3.15))
    ax.plot([6.55, 6.55], [3.15, 3.6], color=EDGE, lw=0.6)
    ax.text(4.33, 3.36, "+", fontsize=8, ha="right")
    ax.text(4.62, 2.86, "$-$", fontsize=8)
    # bottom path (baseline estimate)
    ax.plot([0.85, 0.85], [3.15, 1.25], color=EDGE, lw=0.8, zorder=2)
    arrow(ax, (0.85, 1.25), (1.0, 1.25))
    box(ax, 1.38, 1.25, 0.76, 0.7, "A", "box$6^4$ $\\downarrow$6")
    box(ax, 2.25, 1.25, 0.76, 0.7, "B", "box$6^3$ $\\downarrow$6")
    box(ax, 3.5, 1.25, 1.2, 0.7, "L", "27-tap LP 0.5 Hz")
    box(ax, 4.75, 1.25, 0.76, 0.7, "D", "$\\uparrow$6 box$6^3$")
    box(ax, 5.62, 1.25, 0.76, 0.7, "E", "$\\uparrow$6 box$6^4$")
    for a, b in ((1.76, 1.87), (2.63, 2.9), (4.1, 4.37), (5.13, 5.24)):
        arrow(ax, (a, 1.25), (b + 0.0001, 1.25))
    ax.plot([6.0, 6.3, 6.3], [1.25, 1.25, 2.0], color=EDGE, lw=0.8, zorder=2)
    ax.plot([6.3, 4.55], [2.0, 2.0], color=EDGE, lw=0.8, zorder=2)
    arrow(ax, (4.55, 2.0), (4.55, 2.94))
    ax.text(5.0, 2.08, "baseline", fontsize=6.3, ha="center", va="bottom", color="0.3")
    ax.text(3.5, 0.58, "one shared DSP48: 29.6 multiply-accumulates, 50.4 clock cycles per sample",
            ha="center", fontsize=6.3, color=GREEN)
    fig.tight_layout(pad=0.05)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, f"fig_arch.{ext}"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
