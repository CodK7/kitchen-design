"""
Drawing kit in the project's design-system style (paper, ink, hairline; Instrument Serif / Sans, IBM Plex Mono).
Plans are drawn in the kitchen frame: d to the right, w downward (window wall at the top), like base-shell-plan.png.
"""
from __future__ import annotations
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon as MPoly, Rectangle, Arc, FancyBboxPatch, Circle
import ksite

HERE = Path(__file__).resolve().parent
for f in (HERE / "fonts").glob("*.ttf"):
    fm.fontManager.addfont(str(f))

SERIF, SANS, MONO = "Instrument Serif", "Instrument Sans", "IBM Plex Mono"

C = dict(
    paper="#F6F1EA", raised="#FBF8F3", ink="#2E2620", muted="#6B5E52", hair="#D6CBBD",
    taupe="#8A715C", cream="#E6D7C1", trav="#A79A8C", marble="#ECE9E4",
    bronze="#9C7A4F", stone="#EDE6DA", glass="#BFD3D6", wall="#5B5049", lime="#EFE8DD",
    green="#7C8B6A", red="#B4553A", blue="#4F6D7A",
)

plt.rcParams.update({
    "font.family": SANS, "font.size": 9, "axes.edgecolor": C["ink"], "text.color": C["ink"],
    "figure.facecolor": C["paper"], "savefig.facecolor": C["paper"], "axes.facecolor": C["paper"],
})


def plan_axes(ax, pad=0.6, dlim=(-0.6, 7.9), wlim=(-0.7, 6.2)):
    ax.set_aspect("equal")
    ax.set_xlim(*dlim)
    ax.set_ylim(wlim[1], wlim[0])      # w grows downward
    ax.axis("off")


def draw_shell(ax, lw=1.0, show_beams=True, label=True, fill_walls=True):
    """Walls, windows, doors and beams of the shell around the kitchen (2D, from ksite)."""
    wallc = C["wall"]
    # walls as filled rectangles, minus window openings drawn on top
    for name, (d0, d1, w0, w1) in ksite.WALLS.items():
        if name == "door_h_wall_head":
            continue
        ax.add_patch(Rectangle((d0, w0), d1 - d0, w1 - w0, fc=wallc if fill_walls else "none", ec=wallc, lw=0.4, zorder=5))
    # door-4 opening (cut the wall)
    o = ksite.DOOR_4
    ax.add_patch(Rectangle((5.25, o["w0"]), 0.24, o["w1"] - o["w0"], fc=C["paper"], ec="none", zorder=6))
    # door H opening (wall is only above the head) -> clear the jamb wall area there
    ax.add_patch(Rectangle((0.06, 4.26), 0.24, 1.29, fc=C["paper"], ec="none", zorder=6))
    ax.add_patch(Rectangle((-0.24, 4.29), 0.30, 1.30, fc=C["paper"], ec="none", zorder=6))
    # window openings in the window wall
    for wd in (ksite.WINDOW_BIG, ksite.WINDOW_SLOT):
        ax.add_patch(Rectangle((wd["d0"], -0.24), wd["d1"] - wd["d0"], 0.24, fc=C["paper"], ec="none", zorder=6))
        ax.plot([wd["d0"], wd["d1"]], [-0.12, -0.12], color=C["blue"], lw=1.6, zorder=7)
        ax.plot([wd["d0"], wd["d0"]], [-0.24, 0], color=wallc, lw=0.6, zorder=7)
        ax.plot([wd["d1"], wd["d1"]], [-0.24, 0], color=wallc, lw=0.6, zorder=7)
    # beams overhead, dashed
    if show_beams:
        for key in ("B4", "B2_corridor", "B6_stub"):
            d0, d1, w0, w1, bz, _ = ksite.BEAMS[key]
            ax.add_patch(Rectangle((d0, w0), d1 - d0, w1 - w0, fc="none", ec=C["ink"], lw=0.7, ls=(0, (4, 3)), zorder=9))
        if label:
            ax.text(5.01, -0.42, "B4 over (dashed), bottom 2.78-2.90", ha="center", va="bottom", fontsize=6.5,
                    color=C["muted"], family=MONO)


def draw_service_points(ax, gas_d=1.80):
    sp = ksite.SINK_POINT
    ax.plot([0.0], [sp["w"]], marker="o", ms=4, color=C["blue"], zorder=12)
    ax.plot([gas_d], [0.0], marker="s", ms=4, color=C["red"], zorder=12)


def rect(ax, d0, d1, w0, w1, fc, ec=None, lw=0.6, z=8, alpha=1.0, hatch=None, ls="-"):
    ax.add_patch(Rectangle((min(d0, d1), min(w0, w1)), abs(d1 - d0), abs(w1 - w0), fc=fc, ec=ec or C["ink"], lw=lw,
                           zorder=z, alpha=alpha, hatch=hatch, ls=ls))


def poly(ax, pts, fc, ec=None, lw=0.6, z=8, alpha=1.0, ls="-"):
    ax.add_patch(MPoly(pts, closed=True, fc=fc, ec=ec or C["ink"], lw=lw, zorder=z, alpha=alpha, ls=ls))


def swatch_row(ax, x, y, items, size=0.9, gap=0.25, label_fs=7.5):
    """items: list of (hex, label, code). Drawn in axes data coords."""
    for i, (hx, lab, code) in enumerate(items):
        xx = x + i * (size + gap)
        ax.add_patch(Rectangle((xx, y), size, size, fc=hx, ec=C["hair"], lw=0.6))
        ax.text(xx, y + size + 0.12, lab, fontsize=label_fs, va="top", ha="left", color=C["ink"], weight="bold")
        ax.text(xx, y + size + 0.38, code, fontsize=6.3, va="top", ha="left", color=C["muted"], family=MONO)


def dim(ax, p0, p1, text, off=0.18, fs=6.5, color=None, side=1):
    """Linear dimension between p0 and p1 (data coords), offset perpendicular by off."""
    color = color or C["ink"]
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L == 0:
        return
    nx, ny = -(y1 - y0) / L * side, (x1 - x0) / L * side
    a0 = (x0 + nx * off, y0 + ny * off)
    a1 = (x1 + nx * off, y1 + ny * off)
    ax.plot([x0, a0[0]], [y0, a0[1]], color=color, lw=0.35, zorder=20)
    ax.plot([x1, a1[0]], [y1, a1[1]], color=color, lw=0.35, zorder=20)
    ax.plot([a0[0], a1[0]], [a0[1], a1[1]], color=color, lw=0.5, zorder=20)
    for (px, py) in (a0, a1):
        ax.plot([px - 0.035 * (nx + (x1 - x0) / L), px + 0.035 * (nx + (x1 - x0) / L)],
                [py - 0.035 * (ny + (y1 - y0) / L), py + 0.035 * (ny + (y1 - y0) / L)], color=color, lw=0.7, zorder=20)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    if ang > 90:
        ang -= 180
    if ang < -90:
        ang += 180
    mx, my = (a0[0] + a1[0]) / 2 + nx * 0.07, (a0[1] + a1[1]) / 2 + ny * 0.07
    ax.text(mx, my, text, fontsize=fs, ha="center", va="center", rotation=-ang, family=MONO, color=color, zorder=21,
            bbox=dict(fc=C["paper"], ec="none", pad=0.6))


def title_block(fig, title, subtitle, sheet="", note="All sizes in mm unless noted. Frame: d from the hall-side wall, w from the window wall."):
    fig.text(0.035, 0.955, title, family=SERIF, fontsize=26, va="top", color=C["ink"])
    fig.text(0.035, 0.895, subtitle, fontsize=9.5, va="top", color=C["muted"])
    fig.text(0.965, 0.955, sheet, fontsize=8, va="top", ha="right", color=C["muted"], family=MONO)
    fig.text(0.035, 0.025, note, fontsize=7, va="bottom", color=C["muted"])
    fig.text(0.965, 0.025, "Kitchen · claude-design · 2026-11-20", fontsize=7, va="bottom", ha="right", color=C["muted"])


def north_arrow(ax, x, y, s=0.35):
    # window wall faces N 10 deg E: north points to -w rotated 10 deg toward +d
    a = math.radians(10)
    dx, dy = math.sin(a) * s, -math.cos(a) * s
    ax.annotate("", xy=(x + dx, y + dy), xytext=(x, y), arrowprops=dict(arrowstyle="-|>", color=C["ink"], lw=0.8))
    ax.text(x + dx * 1.35, y + dy * 1.35, "N", ha="center", va="center", fontsize=8, family=SERIF)
