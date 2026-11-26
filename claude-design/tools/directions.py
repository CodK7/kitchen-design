"""Step 1: three clearly different directions, each a small plan, a mood palette and a few lines.
Writes claude-design/directions/direction-{A,B,C}.png and a comparison sheet."""
from __future__ import annotations
import math
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Wedge
from shapely.geometry import Point
import kdraw as K
from kdraw import C
from kgeom import rrect, stadium

OUT = Path(__file__).resolve().parents[1] / "directions"
OUT.mkdir(exist_ok=True)


def P(poly):
    return list(poly.exterior.coords)


def common_runs(ax, hall_end=3.59, fridge_landing=(1.22, 2.37), tall=(0.62, 1.22), cab_mat="taupe",
                tall_mat="taupe", bridge_mat="cream", hob_d=1.80):
    # window run: full length, 0.62 deep
    K.rect(ax, 0.0, 7.26, 0.0, 0.62, C[cab_mat], lw=0.5)
    K.rect(ax, hob_d - 0.45, hob_d + 0.45, 0.06, 0.56, "#3a332d", lw=0.4, z=9)           # hob
    # hall run
    K.rect(ax, 0.0, 0.62, 0.62, hall_end, C[cab_mat], lw=0.5)
    K.rect(ax, 0.08, 0.52, 1.80, 2.50, C["marble"], lw=0.4, z=9)                           # sink
    # end wall: tall unit, landing counter, fridge housing
    K.rect(ax, 6.66, 7.26, tall[0], tall[1], C[tall_mat], lw=0.5)
    K.rect(ax, 6.66, 7.26, fridge_landing[0], fridge_landing[1], C[cab_mat], lw=0.5)
    K.rect(ax, 6.46, 7.26, 2.37, 4.02, C[bridge_mat], lw=0.5)
    K.rect(ax, 6.49, 7.21, 2.42, 3.12, "#d8cdbd", lw=0.4, z=9)
    K.rect(ax, 6.46, 7.21, 3.20, 3.95, "#d8cdbd", lw=0.4, z=9)


def path_band(ax):
    K.rect(ax, 0.30, 5.25, 4.45, 5.35, "none", ec=C["green"], lw=0.6, ls=(0, (2, 2)), z=4)
    ax.annotate("", xy=(0.45, 4.9), xytext=(5.1, 4.9),
                arrowprops=dict(arrowstyle="-|>", color=C["green"], lw=0.8))


def stools(ax, ds, w, r=0.21):
    for d in ds:
        ax.add_patch(Circle((d, w), r, fc=C["cream"], ec=C["ink"], lw=0.5, zorder=9))


def sheet(key, title, idea, palette, lines, scores, draw):
    fig = plt.figure(figsize=(13.0, 7.6), dpi=130)
    K.title_block(fig, f"Direction {key} · {title}", idea, sheet=f"directions/direction-{key}")
    ax = fig.add_axes([0.02, 0.08, 0.58, 0.78])
    K.plan_axes(ax)
    K.draw_shell(ax)
    K.draw_service_points(ax)
    draw(ax)
    path_band(ax)
    K.north_arrow(ax, 7.6, 5.7)
    # right column
    rx = fig.add_axes([0.62, 0.08, 0.35, 0.78])
    rx.set_xlim(0, 10)
    rx.set_ylim(10, 0)
    rx.axis("off")
    rx.text(0, 0.2, "PALETTE", fontsize=7.5, weight="bold", color=C["muted"])
    K.swatch_row(rx, 0, 0.55, palette, size=1.35, gap=0.28, label_fs=7)
    y = 3.25
    rx.text(0, y, "THE MOVES", fontsize=7.5, weight="bold", color=C["muted"])
    y += 0.45
    for ln in lines:
        rx.text(0, y, "·  " + ln, fontsize=8.6, va="top", wrap=True, color=C["ink"])
        y += 0.62
    y += 0.2
    rx.text(0, y, "SCORE (1-5)", fontsize=7.5, weight="bold", color=C["muted"])
    y += 0.45
    tot = 0
    for i, (lab, v) in enumerate(scores):
        xx = (i % 3) * 3.3
        yy = y + (i // 3) * 0.75
        rx.text(xx, yy, lab, fontsize=8, color=C["muted"])
        rx.text(xx + 2.2, yy, f"{v}", fontsize=13, family=K.SERIF, va="center", color=C["ink"])
        tot += v * (2 if lab in ("wonder", "calm") else 1)
    rx.text(0, y + 1.75, f"weighted total {tot} / 40   (wonder and calm count twice)", fontsize=8, family=K.MONO,
            color=C["ink"])
    fig.savefig(OUT / f"direction-{key}.png", dpi=130)
    plt.close(fig)
    return tot


# -------------------------------------------------------------------------------------------------
def draw_A(ax):
    common_runs(ax)
    # lantern screen: straight part + half-round end on the old wall-2 line
    scr = rrect(0.0, 3.59, 1.25, 4.19, r=0.30, corners={"ne", "se"})
    K.poly(ax, P(scr), C["taupe"], lw=0.5)
    ax.plot([0.04, 0.95], [4.17, 4.17], color="#f3c27a", lw=3.0, zorder=10, solid_capstyle="butt")   # glowing glass
    # island on the window axis, radiused, fluted taupe
    isl = rrect(1.82, 1.82, 5.10, 3.02, r=0.20)
    K.poly(ax, P(isl), C["stone"], lw=0.7)
    K.poly(ax, P(rrect(1.86, 1.86, 5.06, 2.67, r=0.16)), C["taupe"], lw=0.4, alpha=0.55)
    K.rect(ax, 2.06, 2.66, 1.86, 2.20, "#cfc3b2", lw=0.4, z=10)          # fridge drawers
    stools(ax, [2.22, 2.84, 3.46, 4.08, 4.70], 3.17)
    # wall cupboards over the slot window (dashed: above)
    K.rect(ax, 5.125, 7.26, 0.0, 0.35, "none", ec=C["ink"], lw=0.6, ls=(0, (3, 2)), z=11)
    # threshold light line under B4 + bronze floor line
    ax.plot([0.10, 5.45], [5.05, 5.05][0:1] * 2, alpha=0)
    ax.plot([5.05, 5.05], [0.05, 5.50], color="#e0a95a", lw=2.2, zorder=10, alpha=0.9)
    ax.axvline(3.46, color=C["muted"], lw=0.4, ls=(0, (6, 3)), zorder=3)
    ax.text(3.46, 6.05, "window axis d 3460", ha="center", fontsize=6.5, family=K.MONO, color=C["muted"])
    # herb sill
    K.rect(ax, 2.81, 4.11, 0.02, 0.16, C["green"], lw=0.3, z=10)


def draw_B(ax):
    common_runs(ax, cab_mat="cream", tall_mat="cream", bridge_mat="cream", hall_end=3.99)
    K.rect(ax, 0.0, 0.62, 0.62, 1.22, "#cfc3b2", lw=0.4, z=10)      # under-counter fridge at the elbow
    # thin plaster fin with an art niche facing the hall
    K.rect(ax, 0.0, 1.30, 3.99, 4.19, C["lime"], lw=0.6)
    # long island to the fridge aisle limit, square, waterfall marble ends
    K.rect(ax, 1.82, 5.26, 1.77, 2.87, C["taupe"], lw=0.7)
    K.rect(ax, 1.82, 1.88, 1.77, 2.87, C["marble"], lw=0.4, z=10)
    K.rect(ax, 5.20, 5.26, 1.77, 2.87, C["marble"], lw=0.4, z=10)
    stools(ax, [2.24, 2.94, 3.64, 4.34, 5.04], 3.02)
    K.rect(ax, 4.40, 7.26, 0.0, 0.35, "none", ec=C["ink"], lw=0.6, ls=(0, (3, 2)), z=11)
    ax.plot([2.40, 4.70], [2.32, 2.32], color="#e0a95a", lw=2.0, zorder=10)        # linear pendant


def draw_C(ax):
    common_runs(ax, cab_mat="taupe", tall_mat="taupe", bridge_mat="taupe", hall_end=3.59)
    K.rect(ax, 0.0, 0.62, 0.62, 1.22, "#cfc3b2", lw=0.4, z=10)
    # tall fluted pantry block as the screen
    K.rect(ax, 0.0, 1.25, 3.59, 4.19, "#6f5a48", lw=0.6)
    # hearth: hood mantel and tile 1 panel
    K.rect(ax, 1.20, 2.40, 0.0, 0.70, "none", ec=C["red"], lw=0.9, ls=(0, (3, 2)), z=11)
    # stone table island, shorter, rounded short ends
    K.poly(ax, P(stadium(2.01, 1.82, 4.91, 2.92)), C["marble"], lw=0.7)
    stools(ax, [2.66, 3.26, 3.86, 4.46], 3.08)
    K.rect(ax, 5.39, 7.26, 0.0, 0.35, "none", ec=C["ink"], lw=0.6, ls=(0, (3, 2)), z=11)
    for d in (2.86, 3.46, 4.06):
        ax.add_patch(Circle((d, 2.37), 0.17, fc="none", ec="#e0a95a", lw=1.2, zorder=10))


if __name__ == "__main__":
    pal_A = [("#8A715C", "Taupe", "matt"), ("#E6D7C1", "Cream", "gloss"), ("#EDE6DA", "Warm Calacatta", "honed"),
             ("#A79A8C", "Travertine", "Tile 2"), ("#9C7A4F", "Bronze", "brushed")]
    pal_B = [("#E6D7C1", "Cream", "gloss, lead"), ("#8A715C", "Taupe", "island only"), ("#ECE9E4", "Tile 1", "waterfalls"),
             ("#A79A8C", "Travertine", "floor + splash"), ("#EFE8DD", "Lime plaster", "fin")]
    pal_C = [("#8A715C", "Taupe", "everywhere low"), ("#6f5a48", "Deep taupe", "fluted pantry"),
             ("#ECE9E4", "Tile 1", "hearth, book-match"), ("#E6D7C1", "Cream", "uppers"), ("#5c4632", "Smoked oak", "shelves")]
    tA = sheet("A", "North Lantern",
               "A north room with no winter sun becomes a lantern: warm surfaces that hold light, and light that comes from inside the furniture.",
               pal_A,
               ["Island 3.28 m on the big window's axis; far end on B4's far face.",
                "Fridge drawers in the island carry the triangle (1.93 / 1.34 / 1.77 m).",
                "The screen at door H is a lantern: reeded glass lit from within on the guests' side.",
                "Where the old storage wall stood (B4): a line of light above, a bronze line in the floor.",
                "Taupe below, Cream above, everything stops at 2.35 with a warm glow over it.",
                "Herb sill in the big window; horizon painting on the south wall on the same axis."],
               [("wonder", 5), ("calm", 4), ("function", 5), ("storage", 4), ("buildability", 4), ("cost", 3)], draw_A)
    tB = sheet("B", "Gallery of Horizons",
               "Bright and horizontal: Cream gloss runs round the room like a gallery wall, and a long taupe island is the only dark object.",
               pal_B,
               ["Longest island (3.44 m, to the fridge aisle), square, Tile 1 waterfall ends.",
                "Under-counter fridge at the hall elbow (site-audit spot).",
                "Thin lime-plaster fin at door H with a lit art niche facing the hall.",
                "Wall cupboards from d 4.40 to the end wall, one long cream band.",
                "Tile 2 on the floor and on the splashback: one calm material.",
                "One long linear pendant over the island."],
               [("wonder", 3), ("calm", 5), ("function", 4), ("storage", 4), ("buildability", 5), ("cost", 4)], draw_B)
    tC = sheet("C", "Stone Hearth",
               "Enveloping and low-lit: the hob wall is a hearth in book-matched marble, and the island is a stone table in front of it.",
               pal_C,
               ["Hood mantel clad in Tile 1, book-matched on the gas axis.",
                "Island as a 2.90 m stone table with round ends; four stools.",
                "Deep-taupe fluted pantry block as the screen at door H (most storage).",
                "Fridge wall fully panelled in Taupe; smoked-oak open shelves.",
                "Three globe pendants; dark, cosy evening mood.",
                "Shorter island trades length for a looser walk round it."],
               [("wonder", 4), ("calm", 3), ("function", 4), ("storage", 5), ("buildability", 4), ("cost", 3)], draw_C)
    print("totals", tA, tB, tC)
