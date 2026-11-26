"""
Brief 2, Step 0: small placement plan for the owner updates (before anything is built).
Output: design/02-owner-updates/update-placement.png (+ .pdf)
Same orientation as the Phase 1 plans: window wall at the bottom, hall on the right, far end (end wall) on the left.
"""
from __future__ import annotations
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc, Circle, FancyArrowPatch, FancyBboxPatch
from shapely.geometry import box as sbox

import ksite
from build_concepts import draw_shell, dim, add_poly, INK, DIM

OUT = Path(__file__).resolve().parents[1] / "02-owner-updates"
TAUPE, CREAM = "#8A715C", "#E6D7C1"
NEW = "#B4552F"            # colour for "new / changed" notes
OLD = "#D9D2C7"            # existing Phase-1 runs, context only

# ---- placement (kitchen frame, metres) -------------------------------------------------------
END = 7.26
LOBBY = 4.02
CAB = 0.60                                     # cabinet depth (carcass), fronts at 0.62 with door
TALL = (0.62, 1.22)                            # tall unit on the end wall, w
COUNTER = (1.22, 2.37)                         # landing worktop on the end wall
PANEL = 0.02
F1 = dict(name="Fridge 1 (assumed 70 W × 72 D × 175 H)", w0=2.42, w1=3.12, depth=0.72, h=1.75)
F2 = dict(name="Fridge 2 (assumed 75 W × 75 D × 185 H)", w0=3.20, w1=3.95, depth=0.75, h=1.85)
REAR_GAP = 0.05
ISLAND = dict(d0=1.82, d1=5.10, w0=1.77, w1=2.87, body_w1=2.52)
STOOLS = [2.26, 2.86, 3.46, 4.06, 4.66]
WALLCAB = (5.39, END)                          # over the slot window, centred on it
SINK = (0.60, 2.15)
HOB = (1.80, 0.60)


def fridge_front(f):
    return END - REAR_GAP - f["depth"]


def main():
    fig = plt.figure(figsize=(14, 9.4))
    ax = fig.add_axes([0.02, 0.05, 0.66, 0.88])
    shell = {"floor": "#D9C9AE", "wall": "#EAE3D6"}
    draw_shell(ax, shell)

    # existing Phase-1 runs (context): window run and hall run
    add_poly(ax, sbox(0.0, 0.0, END, 0.62), fc=OLD, ec=INK, lw=0.4, zorder=4)
    add_poly(ax, sbox(0.0, 0.64, 0.62, 3.80), fc=OLD, ec=INK, lw=0.4, zorder=4)
    ax.text(3.0, 0.31, "window run (as Phase 1) · worktop 0.91", ha="center", va="center", fontsize=6, color=DIM, zorder=5)
    ax.text(0.31, 3.25, "hall run", rotation=90, ha="center", va="center", fontsize=6, color=DIM, zorder=5)
    # hob + sink markers
    ax.add_patch(Rectangle((1.35, 0.06), 0.90, 0.50, fc="#2B2A28", ec="none", zorder=5))
    ax.text(1.80, 0.31, "HOB", color="white", fontsize=6, ha="center", va="center", zorder=6)
    ax.add_patch(Rectangle((0.10, 1.77), 0.42, 0.76, fc="#9AA7AE", ec=INK, lw=0.3, zorder=5))
    ax.text(0.31, 2.15, "SINK", rotation=90, fontsize=5.5, ha="center", va="center", zorder=6)
    # hall-run elbow: candidate place for a small working fridge (option a)
    ax.add_patch(Rectangle((0.0, 0.64), 0.62, 0.60, fc="none", ec="#3C7A4E", lw=1.0, ls=(0, (3, 2)), zorder=6))
    ax.text(0.31, 0.94, "option (a)\nunder-counter\nfridge 60", ha="center", va="center", fontsize=5, color="#3C7A4E", zorder=7)

    # ---- far end (end wall) composition -----------------------------------------------------
    ax.add_patch(Rectangle((END - CAB, 0.0), CAB, 0.62, fc=OLD, ec=INK, lw=0.4, zorder=6))                  # corner worktop
    ax.add_patch(Rectangle((END - CAB, TALL[0]), CAB, TALL[1] - TALL[0], fc=TAUPE, ec=INK, lw=0.7, zorder=7))
    ax.text(END - 0.30, sum(TALL) / 2, "TALL UNIT\n60 · top 2.35", rotation=90, ha="center", va="center", fontsize=5.6, color="white", zorder=8)
    ax.add_patch(Rectangle((END - CAB, COUNTER[0]), CAB, COUNTER[1] - COUNTER[0], fc=CREAM, ec=INK, lw=0.7, zorder=7))
    ax.text(END - 0.30, sum(COUNTER) / 2, "landing worktop\n1.15 (fridge side)", rotation=90, ha="center", va="center", fontsize=5.6, color=INK, zorder=8)
    # surround panels + top bridge (2.35) around the fridges
    pd0 = min(fridge_front(F1), fridge_front(F2)) + 0.04
    for w0 in (COUNTER[1], F1["w1"] + 0.03, LOBBY - PANEL):
        ax.add_patch(Rectangle((pd0, w0), END - pd0, PANEL, fc=TAUPE, ec=INK, lw=0.4, zorder=8))
    ax.add_patch(Rectangle((pd0, COUNTER[1]), END - pd0, LOBBY - COUNTER[1], fc="none", ec=TAUPE, lw=1.0, ls=(0, (5, 2)), zorder=8))
    for f in (F1, F2):
        d0 = fridge_front(f)
        ax.add_patch(Rectangle((d0, f["w0"]), f["depth"], f["w1"] - f["w0"], fc="#F4F1EC", ec=INK, lw=0.8, zorder=9))
        ax.text(d0 + f["depth"] / 2, (f["w0"] + f["w1"]) / 2, f"{'F1' if f is F1 else 'F2'}\n{int(round((f['w1']-f['w0'])*100))}×{int(f['depth']*100)}\nH {f['h']:.2f}",
                rotation=90, ha="center", va="center", fontsize=5.6, zorder=10)
        # door swing 90°, hinge on the right (lobby side) for both -> the two doors never clash
        W = f["w1"] - f["w0"]
        ax.add_patch(Arc((d0, f["w1"]), 2 * W, 2 * W, theta1=180, theta2=270, color=NEW, lw=0.7, zorder=9))
        ax.plot([d0, d0 - W], [f["w1"], f["w1"]], color=NEW, lw=1.2, zorder=9)
    # tall unit door swing
    ax.add_patch(Arc((END - CAB - 0.02, TALL[0]), 1.2, 1.2, theta1=0, theta2=90, color=NEW, lw=0.5, ls=(0, (2, 1.5)), zorder=9))
    # the 2.35 surround note

    # ---- long island ------------------------------------------------------------------------
    I = ISLAND
    ax.add_patch(Rectangle((I["d0"], I["w0"]), I["d1"] - I["d0"], I["body_w1"] - I["w0"], fc=TAUPE, ec=INK, lw=0.8, zorder=7))
    ax.add_patch(Rectangle((I["d0"], I["body_w1"]), I["d1"] - I["d0"], I["w1"] - I["body_w1"], fc=CREAM, ec=INK, lw=0.6, zorder=7))
    ax.text((I["d0"] + I["d1"]) / 2, (I["w0"] + I["body_w1"]) / 2, "LONG ISLAND · free-standing on all four sides · 3.28 × 1.10",
            ha="center", va="center", fontsize=6.2, color="white", zorder=8)
    ax.text(2.75, (I["body_w1"] + I["w1"]) / 2, "worktop overhang 0.35 (knees)", ha="center", va="center", fontsize=5.2, color=INK, zorder=8)
    for d in STOOLS:
        ax.add_patch(Circle((d, 3.03), 0.19, fc="#C9B9A4", ec=INK, lw=0.5, zorder=8))
    ax.text(3.46, 3.35, "5 stools at 0.60 · seating faces the window, out of the cooking aisle", ha="center", fontsize=5.6, color=INK, zorder=8)
    # axes: big-window axis d 3.46 and beam B4
    ax.plot([3.46, 3.46], [-0.35, 4.3], color=NEW, lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=11)
    ax.text(3.46, -0.62, "axis of the big window = island centre (d 3.46)", ha="center", fontsize=5.6, color=NEW, zorder=11)
    ax.plot([5.10, 5.10], [1.6, 3.0], color=NEW, lw=0.6, ls=(0, (2, 2)), zorder=11)

    # aisles
    dim(ax, (2.70, 0.62), (2.70, I["w0"]), 0.0, "1.15", fs=6.2, color=NEW)
    dim(ax, (0.62, 2.30), (I["d0"], 2.30), 0.0, "1.20", fs=6.2, color=NEW)
    dim(ax, (I["d1"], 2.62), (fridge_front(F1), 2.62), 0.0, f"{fridge_front(F1) - I['d1']:.2f}", fs=6.2, color=NEW)
    dim(ax, (I["d0"], 1.77), (I["d1"], 1.77), -0.20, "3.28", fs=6.0)
    # end-wall allocations
    for a, b in ((0.0, 0.62), TALL, COUNTER, (COUNTER[1], LOBBY)):
        dim(ax, (END, a), (END, b), -0.36, f"{b - a:.2f}", fs=5.6)

    # ---- window wall: wall cupboards over the slot window, keep-clear zones -------------------
    ax.add_patch(Rectangle((WALLCAB[0], 0.0), WALLCAB[1] - WALLCAB[0], 0.35, fc=CREAM, ec=NEW, lw=1.0, ls=(0, (4, 2)), alpha=0.85, zorder=10))
    ax.text(sum(WALLCAB) / 2, 0.175, "WALL CUPBOARDS 1.55–2.35 over the slot window\n(glass-front ends, LED inside + under)", ha="center", va="center",
            fontsize=5.0, color=INK, zorder=11)
    for (a, b, t) in ((1.27, 2.33, "hood"), (ksite.WINDOW_BIG["d0"], ksite.WINDOW_BIG["d1"], "big window")):
        ax.add_patch(Rectangle((a, -0.24), b - a, 0.24, fc="none", ec="#8E3B2E", lw=0.0, hatch="xxxx", zorder=10))
        ax.text((a + b) / 2, -0.33, f"nothing above the {t}", ha="center", va="top", fontsize=5.2, color="#8E3B2E", zorder=11)
    ax.text(-0.33, 2.15, "nothing\nabove\nthe sink", ha="center", va="center", fontsize=5.0, color="#8E3B2E", rotation=90, zorder=11)

    # ---- work triangle: as asked (red) vs option (a) (green) ---------------------------------
    Fbig = (fridge_front(F1), (F1["w0"] + F1["w1"]) / 2)
    Fa = (0.60, 0.94)
    for (p, q) in ((SINK, HOB), (HOB, Fbig), (Fbig, SINK)):
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#C0392B", lw=1.0, ls=(0, (4, 2)), zorder=12)
    hf, fs_ = math.dist(HOB, Fbig), math.dist(Fbig, SINK)
    ax.text(5.55, 1.22, f"work triangle (red)\nsink–hob {math.dist(SINK, HOB):.2f}\nhob–fridge {hf:.2f}\nfridge–sink {fs_:.2f}\nlimit 1.2–2.7 each",
            color="#C0392B", fontsize=5.2, ha="center", va="center", zorder=13, bbox=dict(fc="white", ec="#C0392B", lw=0.4, pad=1.2, alpha=0.9))
    for (p, q) in ((SINK, Fa), (HOB, Fa)):
        ax.plot([p[0], q[0]], [p[1], q[1]], color="#3C7A4E", lw=1.0, zorder=12)

    # ---- owner's viewpoint ------------------------------------------------------------------
    eye = (1.15, 3.55)
    ax.add_patch(Circle(eye, 0.12, fc=NEW, ec="white", lw=0.8, zorder=14))
    ax.add_patch(FancyArrowPatch(eye, (2.45, 3.55), arrowstyle="-|>,head_length=6,head_width=3.5", color=NEW, lw=1.6, zorder=14))
    ax.text(1.15, 3.83, "owner stands here,\nfacing the FAR END", ha="center", va="bottom", fontsize=6, color=NEW, weight="bold", zorder=14)
    ax.text(END - 0.95, 0.85, "far end · LEFT\n→ tall unit", ha="center", va="center", fontsize=6.5, color=NEW, weight="bold", zorder=14,
            bbox=dict(fc="white", ec=NEW, lw=0.5, pad=1.5, alpha=0.9))
    ax.text(END - 1.45, 3.15, "far end · RIGHT\n→ two fridges", ha="center", va="center", fontsize=6.5, color=NEW, weight="bold", zorder=14,
            bbox=dict(fc="white", ec=NEW, lw=0.5, pad=1.5, alpha=0.9))
    ax.text(5.0, -0.95, "← LEFT-hand wall when facing the far end = window wall (hood, big window, cabinets, slot window)", ha="center",
            fontsize=6, color=NEW, zorder=14)
    ax.text(6.3, 4.55, "RIGHT-hand wall = lobby wall", ha="center", fontsize=6, color=NEW, zorder=14)

    ax.set_xlim(7.95, -1.35)          # d inverted: far end on the left, hall on the right
    ax.set_ylim(-1.15, 6.25)
    ax.set_aspect("equal")
    ax.axis("off")

    # ---- side panel -------------------------------------------------------------------------
    tx = fig.add_axes([0.69, 0.05, 0.30, 0.88])
    tx.axis("off")
    lines = [
        ("Owner updates · placement check", 13, "bold", INK),
        ("Brief 2 · Step 0 · nothing built yet", 8, "normal", DIM),
        ("", 6, "normal", INK),
        ("How I read the owner's words", 9, "bold", INK),
        ("• Far end = the end wall (d 7.26), seen from the hall side.", 7, "normal", INK),
        ("• LEFT = window-wall corner → tall unit at w 0.62–1.22.", 7, "normal", INK),
        ("• RIGHT = lobby-wall corner → F1 + F2 at w 2.42–3.95.", 7, "normal", INK),
        ("  Matches reference 02 (tall left, counter, fridges right).", 7, "normal", DIM),
        ("", 6, "normal", INK),
        ("Fridges (ASSUMED sizes until models are known)", 9, "bold", INK),
        (f"• F1 70×72×175, F2 75×75×185; rear gap {REAR_GAP:.2f}, 3 cm sides,", 7, "normal", INK),
        ("  ≥ 10 cm air above (bridge from 1.95).", 7, "normal", INK),
        ("• Fronts at d 6.46–6.49; doors open 90°+ and never clash.", 7, "normal", INK),
        (f"• Aisle island → fridges {fridge_front(F1) - ISLAND['d1']:.2f} (≥ 1.20 needed).", 7, "normal", INK),
        ("• Landing: 1.15 m worktop on the handle side (≥ 0.40).", 7, "normal", INK),
        ("• Red arcs = doors at 90°, both hinged on the right.", 7, "normal", INK),
        ("• Taupe surround: side panels + top bridge 1.95–2.35", 7, "normal", INK),
        ("  (a floor-standing tall housing, Rule 5).", 7, "normal", DIM),
        ("", 6, "normal", INK),
        ("Long island", 9, "bold", INK),
        ("• d 1.82–5.10 × w 1.77–2.87, centred on the big window axis;", 7, "normal", INK),
        ("  far end lines up with beam B4 (d 4.91–5.11).", 7, "normal", INK),
        (f"• Aisles: hob 1.15 · dishwasher 1.20 · fridges {fridge_front(F1) - ISLAND['d1']:.2f}.", 7, "normal", INK),
        ("• Free on all 4 sides (no peninsula). 5 stools on the south side.", 7, "normal", INK),
        ("", 6, "normal", INK),
        ("Window wall", 9, "bold", INK),
        ("• Wall cupboards d 5.39–7.26, centred on the slot window.", 7, "normal", INK),
        ("• Clear above: big window, hood, sink (Rule 6 reading).", 7, "normal", INK),
        ("", 6, "normal", INK),
        ("CONFLICT · needs the owner's choice", 9, "bold", "#C0392B"),
        (f"Far-end fridges make the triangle hob→fridge {hf:.2f} m and", 7, "normal", "#C0392B"),
        (f"sink→fridge {fs_:.2f} m (Brief 1: each leg 1.2–2.7 m).", 7, "normal", "#C0392B"),
        ("(a) add a 60 cm under-counter fridge at the hall-run elbow", 7, "normal", "#3C7A4E"),
        ("     → legs 1.21 / 1.25 again (recommended), or", 7, "normal", "#3C7A4E"),
        ("(b) accept the long legs as the owner's decision.", 7, "normal", INK),
    ]
    y = 0.99
    for t, s, w, c in lines:
        tx.text(0.0, y, t, fontsize=s, weight=w, color=c, va="top", transform=tx.transAxes)
        y -= 0.004 + s * 0.0031
    # swatches
    for i, (nm, hx, note) in enumerate((("Taupe", TAUPE, "satin/matt · grounding mass"), ("Cream", CREAM, "gloss · upper + light surfaces"))):
        tx.add_patch(Rectangle((0.0 + i * 0.5, 0.0), 0.12, 0.05, transform=tx.transAxes, fc=hx, ec=INK, lw=0.4))
        tx.text(0.14 + i * 0.5, 0.035, f"{nm} {hx}", fontsize=7, weight="bold", transform=tx.transAxes, va="center")
        tx.text(0.14 + i * 0.5, 0.012, note, fontsize=6, color=DIM, transform=tx.transAxes, va="center")
    fig.text(0.02, 0.965, "Owner updates · placement plan (for approval before building)", fontsize=14, weight="bold", color=INK)
    fig.text(0.02, 0.94, "metres · kitchen frame: d from the hall-side wall, w from the window wall · window wall at the bottom, far end on the left",
             fontsize=7.5, color=DIM)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "update-placement.png", dpi=170, facecolor="white")
    fig.savefig(OUT / "update-placement.pdf", facecolor="white")
    plt.close(fig)
    print("wrote", OUT / "update-placement.png", f"hob-fridge {hf:.2f} sink-fridge {fs_:.2f}")


if __name__ == "__main__":
    main()
