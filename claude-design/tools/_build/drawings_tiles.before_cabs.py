"""
tile-layout.pdf / .png: Tile 2 floor and Tile 1 wall setting-out, joints, grout, book-matching, quantities +10 %,
and one alternative. Every tiled region is read from kitchen-design.glb (tile2_floor, tile1_*); the joint rules are
the same ones build_design.py uses for the textures, so the drawing, the model and the renders agree.

  py -3.14 drawings.py tiles
"""
from __future__ import annotations
import math

import numpy as np
from shapely.geometry import Polygon, LineString, box as sbox
from shapely.ops import unary_union
from matplotlib.patches import Polygon as MPoly, Rectangle

import kdraw
from kdraw import C, SERIF, SANS, MONO, plt, rect
import ksite
import check_rules as cr
from drawings import objects, DESIGN, A2, MM, scaled_axes, save, shell_plan, D
from drawings_elev import proj_poly

TILE_L, TILE_W = 1.20, 0.60
TILE_A = TILE_L * TILE_W
T1_FILL, T2_FILL = "#F8F5F0", "#E2D4BF"
NARROW_FILL, HIDDEN_FILL = "#EBCDBE", "#D9CDBE"
JOINT_T1, JOINT_T2 = "#B9AD9D", "#8F7D69"
AXIS, GAS_D, SINK_W = 3.46, 1.80, 2.15
INLAY = sbox(5.135, 0.54, 5.155, 5.55)

FLOOR_DJ = [round(AXIS - 2.40 + TILE_L * k, 3) for k in range(-2, 7)]        # 1.06 + 1.2k: one joint on the axis
FLOOR_WJ = [round(0.02 + TILE_W * k, 3) for k in range(-1, 11)]               # 0.62 / 1.82 / 3.02 = worktop + island edges


def grid_pieces(region, us, vs, min_area=2e-4):
    out = []
    us, vs = sorted(us), sorted(vs)
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            g = region.intersection(sbox(us[i], vs[j], us[i + 1], vs[j + 1]))
            for p in getattr(g, "geoms", [g]):
                if p.geom_type == "Polygon" and p.area > min_area:
                    out.append(p)
    return out


def dims_of(p):
    x0, y0, x1, y1 = p.bounds
    return x1 - x0, y1 - y0


def patch(ax, p, fc, ec=None, lw=0.35, z=5, hatch=None, alpha=1.0, ls="-"):
    for g in getattr(p, "geoms", [p]):
        if g.geom_type != "Polygon" or g.is_empty:
            continue
        ax.add_patch(MPoly(np.asarray(g.exterior.coords), closed=True, fc=fc, ec=ec or "none", lw=lw, zorder=z,
                           hatch=hatch, alpha=alpha, ls=ls))


def bm_mark(ax, x, z0, z1, label="book-match", fs=4.6, flip=False):
    """Mirror axis: dash-dot line and two small facing triangles."""
    ax.plot([x, x], [z0, z1], color=C["bronze"], lw=0.7, ls=(0, (6, 2, 1, 2)), zorder=30)
    s = 0.045
    zz = z1 + 0.07
    sgn = -1 if ax.xaxis_inverted() else 1
    for side in (-1, 1):
        xx = x + side * sgn * 0.03
        ax.add_patch(MPoly([(xx, zz - s / 2), (xx, zz + s / 2), (xx + side * sgn * s * 1.3, zz)], closed=True,
                           fc=C["bronze"], ec="none", zorder=31))
    ax.text(x, zz + 0.06, label, fontsize=fs, family=MONO, ha="center", va="bottom", color=C["bronze"], zorder=31)


def chain(ax, cuts, z, fs=4.6, color=None, min_lab=0.0):
    """Dimension chain along x at height z through the sorted positions in cuts (labels in mm)."""
    color = color or C["ink"]
    cuts = sorted(cuts)
    ax.plot([cuts[0], cuts[-1]], [z, z], color=color, lw=0.4, zorder=20)
    for c in cuts:
        ax.plot([c - 0.02, c + 0.02], [z - 0.02, z + 0.02], color=color, lw=0.6, zorder=20)
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a >= min_lab:
            ax.text((a + b) / 2, z + 0.025, f"{(b - a) * 1000:.0f}", fontsize=fs, family=MONO, ha="center", va="bottom",
                    color=color, zorder=21)


# ------------------------------------------------------------------------------------------------
def floor_data(O):
    room = Polygon(ksite.OUTLINE)
    region = room.difference(INLAY)
    hidden = unary_union([o.fp for o in O.values() if o.z0 < 0.02 and
                          o.cat in ("plinth", "appliance", "screen", "tall", "base", "island")]).buffer(0.08)
    P = grid_pieces(region, FLOOR_DJ, FLOOR_WJ)
    rows = []
    for p in P:
        ld, lw = dims_of(p)
        full = p.area > TILE_A - 1e-3
        hid = p.difference(hidden).area < 0.05 * p.area
        narrow = (ld < TILE_L / 3 - 1e-6) or (lw < TILE_W / 3 - 1e-6)
        rows.append(dict(p=p, ld=ld, lw=lw, full=full, hidden=hid, narrow=narrow and not full))
    return dict(room=room, region=region, hidden=hidden, rows=rows, net=region.area)


def wall_regions(O):
    """Tile 1 surfaces from the model, projected on their own wall: (u, z) for walls, plus counted pieces."""
    get = lambda pre: [o for n, o in O.items() if n.startswith(pre)]
    win_h = unary_union([proj_poly(o, "d") for o in get("tile1_splash_window_wall_") if not o.name.endswith("_hob")])
    win_v = unary_union([proj_poly(o, "d") for o in get("tile1_splash_window_wall_hob")])
    hall = unary_union([proj_poly(o, "w") for o in get("tile1_splash_hall_wall")])
    end = unary_union([proj_poly(o, "w") for o in get("tile1_splash_end_wall")])
    area = lambda pre: sum(o.mesh.area for o in get(pre))
    R = {}
    R["window"] = dict(region=unary_union([win_h, win_v]),
                       pieces=grid_pieces(win_h, [round(GAS_D + s * TILE_L * k, 3) for k in range(0, 7) for s in (1, -1)],
                                          [0.91 + TILE_W * k for k in range(-1, 4)])
                       + grid_pieces(win_v, [1.20, 1.80, 2.40], [0.91, 2.11]),
                       area=area("tile1_splash_window_wall"))
    R["hall"] = dict(region=hall, pieces=grid_pieces(hall, [round(SINK_W + s * TILE_L * k, 3) for k in range(0, 4) for s in (1, -1)],
                                                    [0.91 + TILE_W * k for k in range(-1, 4)]), area=area("tile1_splash_hall_wall"))
    R["end"] = dict(region=end, pieces=grid_pieces(end, [round(1.17 + TILE_L * k, 3) for k in range(-2, 3)],
                                                  [0.91 + TILE_W * k for k in range(-1, 4)]), area=area("tile1_splash_end_wall"))
    R["slot"] = dict(pieces=get("tile1_slot_reveal"), area=area("tile1_slot_reveal"))
    R["niche"] = dict(pieces=get("tile1_screen_niche"), area=area("tile1_screen_niche"))
    return R


# ------------------------------------------------------------------------------------------------
def draw_floor(fig, O, F):
    xlim, ylim = (-0.55, 7.85), (-0.45, 5.95)
    ax = scaled_axes(fig, 20, 135, xlim, ylim, 30, invert_y=True)
    fig.text(20 * MM / A2[0], 362 * MM / A2[1], "Floor · Tile 2", family=SERIF, fontsize=17, va="bottom")
    fig.text(20 * MM / A2[0], 355 * MM / A2[1], "LYRA BEIGE travertine-look porcelain, 60 × 120 matt (Sohar) · choice A: stack bond, "
             "long side along the window wall · 1:30", fontsize=7.6, color=C["muted"], va="bottom")
    for r in F["rows"]:
        fc = T2_FILL
        hatch = None
        if r["hidden"]:
            fc, hatch = HIDDEN_FILL, "////"
        elif r["narrow"]:
            fc = NARROW_FILL
        patch(ax, r["p"], fc, ec=JOINT_T2, lw=0.45, z=3, hatch=hatch)
    plt.rcParams["hatch.color"] = "#BFB2A2"
    plt.rcParams["hatch.linewidth"] = 0.3
    # units over the floor (light outlines) so the hidden pieces read
    for o in O.values():
        if o.cat == "plinth" or (o.cat == "appliance" and o.name.count("_") == 1):
            patch(ax, o.fp, "none", ec=C["muted"], lw=0.35, z=6, ls=(0, (2, 2)))
    isl = [o for n, o in O.items() if n == "island_slab"]
    for o in isl:
        patch(ax, o.fp, "none", ec=C["ink"], lw=0.6, z=7, ls=(0, (6, 3)))
    rect(ax, 5.135, 5.155, 0.54, 5.55, fc=C["bronze"], ec=C["bronze"], lw=0.3, z=8)
    shell_plan(ax, beams=False)
    # axis and alignment
    ax.plot([AXIS, AXIS], [-0.32, 5.85], color=C["red"], lw=0.6, ls=(0, (8, 3, 2, 3)), zorder=9)
    ax.text(AXIS, -0.36, "joint on the window + island axis  d 3.46", fontsize=5.6, family=MONO, color=C["red"],
            ha="center", va="bottom")
    for wv, lab in ((0.62, "joint = worktop front 0.62"), (1.82, "joint = island edge 1.82"), (3.02, "joint = island edge 3.02")):
        ax.plot([7.30, 7.62], [wv, wv], color=C["red"], lw=0.5, zorder=9)
        ax.text(7.64, wv, lab, fontsize=5.0, family=MONO, color=C["red"], va="center", ha="left")
    # setting-out point
    sx, sy = AXIS, 1.82
    ax.add_patch(plt.Circle((sx, sy), 0.07, fc="none", ec=C["red"], lw=0.8, zorder=12))
    ax.plot([sx - 0.12, sx + 0.12], [sy, sy], color=C["red"], lw=0.6, zorder=12)
    ax.plot([sx, sx], [sy - 0.12, sy + 0.12], color=C["red"], lw=0.6, zorder=12)
    ax.annotate("START: first tile corner\naxis × island edge", xy=(sx + 0.05, sy - 0.05), xytext=(4.25, 1.38),
                fontsize=5.4, family=MONO, color=C["red"], arrowprops=dict(arrowstyle="-", lw=0.5, color=C["red"]),
                bbox=dict(fc=C["paper"], ec="none", pad=0.4, alpha=0.9), zorder=13)
    # one full tile dimensioned + laying direction
    kdraw.dim(ax, (2.26, 2.42), (3.46, 2.42), "1200", off=-0.10, fs=5.4)
    kdraw.dim(ax, (2.26, 2.42), (2.26, 3.02), "600", off=0.10, fs=5.4)
    ax.annotate("", xy=(4.55, 2.72), xytext=(3.75, 2.72), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=C["ink"]), zorder=12)
    ax.text(4.15, 2.80, "long side along d:\nthe travertine lines run one way", fontsize=5.0, family=MONO, ha="center", va="top",
            zorder=12, bbox=dict(fc=C["paper"], ec="none", pad=0.3, alpha=0.85))
    # edge cuts (labels in mm)
    edge = [(0.53, 4.75, "1060\n(440 seen)"), (7.16, 3.2, "200\nunder\nunits"), (2.0, 0.01, ""), (2.0, 5.485, "")]
    ax.text(0.53, 4.85, "1060 · 440 seen\npast the hall run", fontsize=4.8, family=MONO, ha="center", va="top", color=C["ink"],
            zorder=12, bbox=dict(fc=C["paper"], ec="none", pad=0.25, alpha=0.8))
    ax.text(7.16, 2.30, "200\nunder\nunits", fontsize=4.6, family=MONO, ha="center", va="center", zorder=12, color=C["muted"])
    ax.annotate("20 under the plinth", xy=(1.6, 0.01), xytext=(1.25, -0.28), fontsize=4.8, family=MONO, color=C["muted"],
                arrowprops=dict(arrowstyle="-", lw=0.4, color=C["muted"]), zorder=12)
    ax.annotate("130 strip along the corridor wall", xy=(2.6, 5.49), xytext=(2.2, 5.88), fontsize=4.8, family=MONO,
                color=C["red"], arrowprops=dict(arrowstyle="-", lw=0.4, color=C["red"]), zorder=45)
    ax.annotate("95 threshold strip,\ninlay → door 4", xy=(5.20, 4.85), xytext=(5.62, 4.70), fontsize=4.8, family=MONO,
                color=C["red"], arrowprops=dict(arrowstyle="-", lw=0.4, color=C["red"]), zorder=45,
                bbox=dict(fc=C["paper"], ec="none", pad=0.25, alpha=0.85))
    ax.annotate("bronze inlay 20 mm\n(set in the cut)", xy=(5.145, 1.0), xytext=(5.55, 0.75), fontsize=4.8, family=MONO,
                color=C["bronze"], arrowprops=dict(arrowstyle="-", lw=0.4, color=C["bronze"]), zorder=12,
                bbox=dict(fc=C["paper"], ec="none", pad=0.25, alpha=0.85))
    ax.text(0.15, 5.0, "door H", fontsize=5.4, family=MONO, color=C["muted"], ha="center", rotation=90, va="center", zorder=45)
    kdraw.north_arrow(ax, -0.30, 5.55, s=0.30)
    # scale bar
    for i in range(4):
        ax.add_patch(Rectangle((0.0 + i * 0.5, 6.10), 0.5, 0.05, fc=C["ink"] if i % 2 == 0 else C["paper"], ec=C["ink"],
                               lw=0.4, zorder=30, clip_on=False))
    ax.text(2.15, 6.125, "2 m   1:30", fontsize=5.6, family=MONO, va="center", ha="left")
    return ax


def wall_context(ax, kind):
    """Light context: limewash, worktop line, base run, wall units / hood / windows / tall units outlined."""
    hair = C["muted"]
    if kind == "window":
        ax.add_patch(Rectangle((0, 0.40), 7.26, 1.95, fc=C["lime"], ec="none", zorder=0))
        ax.add_patch(Rectangle((2.71, 1.00), 1.50, 1.35, fc="#DDE7E6", ec=C["blue"], lw=0.5, zorder=1))
        ax.add_patch(Rectangle((5.725, 1.00), 1.20, 0.50, fc="#DDE7E6", ec=C["blue"], lw=0.5, zorder=1))
        ax.text(3.46, 1.95, "big window", fontsize=4.8, family=MONO, color=C["blue"], ha="center")
        ax.text(6.325, 1.22, "slot window", fontsize=4.6, family=MONO, color=C["blue"], ha="center")
        ax.add_patch(Rectangle((1.30, 1.61), 1.00, 0.74, fc="none", ec=hair, lw=0.5, ls=(0, (3, 2)), zorder=25))
        ax.text(1.80, 2.02, "hood mantel\n(in front)", fontsize=4.6, family=MONO, ha="center", va="center", color=hair, zorder=25)
        for a0, a1 in ((4.86, 5.725), (5.725, 6.925), (6.925, 7.26)):
            ax.add_patch(Rectangle((a0, 1.51), a1 - a0, 0.84, fc="none", ec=hair, lw=0.4, ls=(0, (3, 2)), zorder=25))
        ax.text(5.90, 2.12, "wall units over the slot window (dashed)", fontsize=4.4, family=MONO, color=hair, ha="center", zorder=25)
        span = (0, 7.26)
    elif kind == "hall":
        ax.add_patch(Rectangle((0, 0.40), 4.19, 1.95, fc=C["lime"], ec="none", zorder=0))
        th, sc = D["heater_unit"], D["screen"]
        ax.add_patch(Rectangle((th["w0"], 0.40), th["w1"] - th["w0"], 1.95, fc=C["taupe"], ec="none", alpha=0.55, zorder=1))
        ax.text((th["w0"] + th["w1"]) / 2, 1.75, "heater unit", fontsize=4.8, family=MONO, ha="center", rotation=90, color=C["ink"], zorder=2)
        ax.add_patch(Rectangle((sc["w0"], 0.40), 4.19 - sc["w0"], 1.95, fc=C["taupe"], ec="none", alpha=0.35, zorder=1))
        ax.text((sc["w0"] + 4.19) / 2, 1.75, "screen", fontsize=4.8, family=MONO, ha="center", rotation=90, color=C["ink"], zorder=2)
        span = (0, th["w0"])
    else:
        ax.add_patch(Rectangle((0, 0.40), 4.02, 1.95, fc=C["lime"], ec="none", zorder=0))
        tu = D["tall_unit"]
        ax.add_patch(Rectangle((tu["w0"], 0.40), tu["w1"] - tu["w0"], 1.95, fc=C["taupe"], ec="none", alpha=0.45, zorder=1))
        ax.text((tu["w0"] + tu["w1"]) / 2, 1.75, "double-door larder", fontsize=4.8, family=MONO, ha="center", rotation=90, color=C["ink"], zorder=2)
        ax.add_patch(Rectangle((2.37, 0.40), 1.65, 1.95, fc=C["cream"], ec="none", alpha=0.6, zorder=1))
        ax.text(2.56, 1.75, "fridge housing", fontsize=4.8, family=MONO, ha="center", rotation=90, color=C["ink"], zorder=2)
        aw = D["art"]
        ax.add_patch(Rectangle((aw["w0"], aw["z0"]), aw["w1"] - aw["w0"], aw["z1"] - aw["z0"], fc="none", ec=hair, lw=0.4, ls=(0, (3, 2)), zorder=25))
        ax.text((aw["w0"] + aw["w1"]) / 2, 1.87, "art (in front)", fontsize=4.6, family=MONO, ha="center", va="center", color=hair, zorder=25)
        span = (0, 2.37)
    # worktop and base run
    a0, a1 = span
    ax.add_patch(Rectangle((a0, 0.87), a1 - a0, 0.04, fc=C["stone"], ec=C["ink"], lw=0.4, zorder=6))
    ax.add_patch(Rectangle((a0, 0.40), a1 - a0, 0.47, fc=C["taupe"], ec="none", alpha=0.55, zorder=1))
    ax.plot([a0, a1], [0.40, 0.40], color=C["hair"], lw=0.3)


def draw_wall(fig, x0, y0, kind, R, xlim, rev, title, sub):
    zlim = (0.40, 2.42)
    ax = scaled_axes(fig, x0, y0, xlim, zlim, 30, invert_x=rev)
    fw, fh = A2
    fig.text(x0 * MM / fw, (y0 + (zlim[1] - zlim[0]) * 1000 / 30 + 9) * MM / fh, title, family=SERIF, fontsize=12, va="bottom")
    fig.text(x0 * MM / fw, (y0 + (zlim[1] - zlim[0]) * 1000 / 30 + 4) * MM / fh, sub, fontsize=6.2, color=C["muted"], va="bottom")
    wall_context(ax, kind)
    W = R[kind]
    for p in W["pieces"]:
        lu, lz = dims_of(p)
        narrow = lu < TILE_L / 3 - 1e-6 and not (kind == "window" and lz > 1.0)
        patch(ax, p, NARROW_FILL if narrow else T1_FILL, ec=JOINT_T1, lw=0.5, z=10)
        if kind == "window" and lz > 1.0:      # the vertical pair: show the hidden part behind the mantel lighter
            patch(ax, p.intersection(sbox(0, 1.61, 8, 3)), "#EFE9DF", ec=JOINT_T1, lw=0.5, z=11)
        cx, cz = p.centroid.x, p.centroid.y
        if kind == "window" and lz > 1.0:
            cz = 1.26
        ax.text(cx, cz, f"{lu * 1000:.0f}", fontsize=4.6, family=MONO, ha="center", va="center", color=C["ink"], zorder=12)
    return ax


def draw_walls(fig, R):
    # window wall
    ax = draw_wall(fig, 320, 268, "window", R, (-0.12, 7.38), False, "Window wall · Tile 1",
                   "looking north · one 600 course laid flat, mirrored on the gas axis · behind the hob a vertical pair, its only joint on the axis")
    bm_mark(ax, GAS_D, 0.91, 1.61, "book-match · gas axis d 1.80")
    xs = [0.0, 0.60, 1.30, 1.80, 2.30, 2.71]
    chain(ax, xs, 0.60, min_lab=0.0)
    chain(ax, [4.21, 5.40, 5.725], 0.60)
    chain(ax, [6.925, 7.26], 0.60)
    ax.text(-0.10, 0.62, "mm", fontsize=4.4, family=MONO, ha="right", va="bottom", color=C["muted"])
    for z, lab in ((0.91, "0.91"), (1.51, "1.51"), (1.61, "1.61 hood band"), (2.11, "2.11")):
        ax.plot([7.30, 7.36], [z, z], color=C["ink"], lw=0.5)
        ax.text(7.40, z, lab, fontsize=4.6, family=MONO, va="center", ha="left")
    ax.annotate("vertical pair 0.91-2.11,\nhidden above 1.61:\nno thin strip under the hood", xy=(2.25, 1.45), xytext=(2.32, 1.82),
                fontsize=4.6, family=MONO, color=C["bronze"], arrowprops=dict(arrowstyle="-", lw=0.4, color=C["bronze"]),
                zorder=40, bbox=dict(fc=C["paper"], ec="none", pad=0.25, alpha=0.85))
    ax.text(5.06, 0.98, "325 and 335 frame the slot window evenly", fontsize=4.4, family=MONO, color=C["muted"], ha="center",
            va="bottom", zorder=40, bbox=dict(fc=T1_FILL, ec="none", pad=0.2))

    # hall wall (seen from the room: w = 0 on the right)
    ax = draw_wall(fig, 320, 180, "hall", R, (-0.12, 4.30), True, "Hall-side wall · Tile 1",
                   "looking west · mirrored on the water point w 2.15 (the tap)")
    bm_mark(ax, SINK_W, 0.91, 1.51, "book-match · water w 2.15")
    chain(ax, [0.0, 0.95, 2.15, D["heater_unit"]["w0"]], 0.60)
    ax.annotate("850 end piece against\nthe heater unit", xy=(2.70, 1.30), xytext=(3.10, 2.10), fontsize=4.6, family=MONO,
                color=C["red"], arrowprops=dict(arrowstyle="-", lw=0.4, color=C["red"]), zorder=40,
                bbox=dict(fc=C["paper"], ec="none", pad=0.25, alpha=0.85))

    # end wall (w to the right)
    ax = draw_wall(fig, 478, 180, "end", R, (-0.12, 2.75), False, "End wall · Tile 1",
                   "looking east · one piece each side of the larder")
    chain(ax, [0.0, 0.62], 0.60)
    chain(ax, [D["tall_unit"]["w1"], 2.37], 0.60)


def draw_details(fig, R):
    fw, fh = A2
    # slot window reveals, unfolded around the opening (1:20)
    ax = scaled_axes(fig, 322, 104, (-0.30, 1.50), (-0.30, 0.78), 20)
    fig.text(322 * MM / fw, 166 * MM / fh, "Slot window reveals · unfolded · 1:20", family=SERIF, fontsize=10.5, va="bottom")
    fig.text(322 * MM / fw, 162 * MM / fh, "sill and both jambs in Tile 1, one piece each; bronze frame on the wall face",
             fontsize=6.0, color=C["muted"], va="bottom")
    ax.add_patch(Rectangle((0, 0), 1.20, 0.50, fc="#DDE7E6", ec=C["blue"], lw=0.5))
    ax.text(0.60, 0.25, "glass 1200 × 500", fontsize=5.0, family=MONO, ha="center", va="center", color=C["blue"])
    for xy, w, h, lab in (((0, -0.105), 1.20, 0.105, "sill 1200 × 105"), ((-0.105, 0), 0.105, 0.50, "105"),
                          ((1.20, 0), 0.105, 0.50, "105")):
        ax.add_patch(Rectangle(xy, w, h, fc=T1_FILL, ec=JOINT_T1, lw=0.6, zorder=5))
    ax.text(0.60, -0.17, "sill 1200 × 105 (sits under the jambs)", fontsize=4.8, family=MONO, ha="center", va="top")
    ax.text(-0.13, 0.25, "jamb 105 × 500", fontsize=4.6, family=MONO, ha="right", va="center", rotation=90)
    ax.text(1.33, 0.25, "jamb 105 × 500", fontsize=4.6, family=MONO, ha="left", va="center", rotation=90)
    for (a, b, c, d) in ((-0.117, -0.117, 1.317, 0.512),):
        ax.add_patch(Rectangle((a, b), c - a, d - b, fc="none", ec=C["bronze"], lw=1.0, zorder=6))

    # niche (1:20)
    ax = scaled_axes(fig, 382, 84, (-0.18, 0.58), (0.85, 2.35), 20)
    fig.text(392 * MM / fw, 166 * MM / fh, "", fontsize=1)
    ax.add_patch(Rectangle((-0.04, 0.85), 0.48, 1.50, fc=C["taupe"], ec="none", alpha=0.45))
    cuts = (0.95, 1.39, 1.82, 2.25)
    for k in range(3):
        ax.add_patch(Rectangle((0, cuts[k]), 0.40, cuts[k + 1] - cuts[k], fc=T1_FILL, ec=JOINT_T1, lw=0.6, zorder=5))
        ax.text(0.20, (cuts[k] + cuts[k + 1]) / 2, f"400 × {(cuts[k + 1] - cuts[k]) * 1000:.0f}", fontsize=4.6, family=MONO,
                ha="center", va="center", zorder=7)
    for zs in (1.38, 1.81):
        ax.add_patch(Rectangle((0, zs), 0.40, 0.025, fc=C["stone"], ec=C["ink"], lw=0.5, zorder=6))
    ax.add_patch(Rectangle((0, 0.95), 0.40, 0.02, fc=C["stone"], ec=C["ink"], lw=0.5, zorder=6))
    ax.text(0.47, 1.60, "joints hidden\nbehind the two\nstone shelves", fontsize=4.6, family=MONO, ha="left", va="center",
            color=C["bronze"])
    ax.text(0.20, 2.30, "screen niche · 1:20", fontsize=5.4, family=SERIF, ha="center", va="bottom")


def quantities(F, R):
    t2_net = F["net"]
    t1 = {k: R[k]["area"] for k in ("window", "hall", "end", "slot", "niche")}
    t1_pieces = {"window": len(R["window"]["pieces"]), "hall": len(R["hall"]["pieces"]), "end": len(R["end"]["pieces"]),
                 "slot": len(R["slot"]["pieces"]), "niche": len(R["niche"]["pieces"])}
    t1_net = sum(t1.values())
    rows = F["rows"]
    return dict(t2_net=t2_net, t2_pieces=len(rows), t2_full=sum(r["full"] for r in rows),
                t2_narrow_seen=sum(r["narrow"] and not r["hidden"] for r in rows),
                t2_tiles=math.ceil(t2_net * 1.10 / TILE_A), t1=t1, t1_pieces=t1_pieces, t1_net=t1_net,
                t1_tiles=math.ceil(t1_net * 1.10 / TILE_A))


def draw_quantities(fig, Q):
    fw, fh = A2
    x, y = 470, 168
    fig.text(x * MM / fw, (y + 6) * MM / fh, "Quantities", family=SERIF, fontsize=13, va="bottom")
    hdr = f"{'':<26}{'net m²':>8}{'+10% m²':>9}{'tiles':>7}"
    lines = [hdr, "-" * 50]
    lines.append(f"{'TILE 2 floor (wall to wall)':<26}{Q['t2_net']:>8.2f}{Q['t2_net'] * 1.1:>9.2f}{Q['t2_tiles']:>7d}")
    lines.append(f"{'  inlay strip deducted':<26}")
    lines.append("")
    lab = dict(window="window wall + hob pair", hall="hall-side wall", end="end wall", slot="slot window reveals",
               niche="screen niche")
    for k in ("window", "hall", "end", "slot", "niche"):
        lines.append(f"{'TILE 1 ' + lab[k] if k == 'window' else '       ' + lab[k]:<26}{Q['t1'][k]:>8.2f}"
                     f"{'':>9}{'':>7}  {Q['t1_pieces'][k]} pcs")
    lines.append(f"{'TILE 1 total':<26}{Q['t1_net']:>8.2f}{Q['t1_net'] * 1.1:>9.2f}{Q['t1_tiles']:>7d}")
    yy = y
    for ln in lines:
        fig.text(x * MM / fw, yy * MM / fh, ln, family=MONO, fontsize=5.9, va="top", color=C["ink"])
        yy -= 3.6
    t1p = sum(Q["t1_pieces"].values())
    notes = [
        f"Tiles = sq m × 1.10 / 0.72, rounded up (one tile = 1.20 × 0.60 = 0.72 sq m).",
        f"Floor: {Q['t2_pieces']} laid pieces, {Q['t2_full']} of them whole; {Q['t2_narrow_seen']} narrow cuts in view",
        f"(the corridor strip and the door-4 threshold). Order {Q['t2_tiles']} tiles, same batch / shade.",
        f"Tile 1: {t1p} cut pieces; the reveals and niche come from the offcuts.",
        f"Order {max(Q['t1_tiles'], 12)} tiles of Tile 1, numbered in sequence for the book-match.",
        "Box size not given: ask Sohar / the Tile 1 supplier and round up to whole boxes.",
    ]
    yy -= 2.0
    for ln in notes:
        fig.text(x * MM / fw, yy * MM / fh, ln, fontsize=5.8, va="top", color=C["muted"])
        yy -= 3.3


def draw_notes(fig, F):
    fw, fh = A2
    x, y = 20, 122
    fig.text(x * MM / fw, y * MM / fh, "Setting out, joints, grout · choice A", family=SERIF, fontsize=12.5, va="bottom")
    L = [
        "Start at the island: the cross joint on the window + island axis d 3.46, the long joints on 0.62 (worktop",
        "front), 1.82 and 3.02 (both island edges). Lay outwards both ways. Every long joint runs unbroken parallel",
        "to the window wall, so the travertine's lines run one way through the room.",
        "Tiled wall to wall before the cabinets go in. Rectified tiles, 2 mm joints, levelling clips.",
        "Adhesive C2TE S1, full bed, back-buttered (large format). Movement joint 5 mm all round under the",
        "plinths and at both door thresholds, silicone in the grout colour.",
        "Ask Sohar for the slip rating: R10 (DIN 51130) or better on the matt Lyra Beige.",
    ]
    yy = y - 3.5
    for ln in L:
        fig.text(x * MM / fw, yy * MM / fh, ln, fontsize=6.4, va="top", color=C["ink"])
        yy -= 3.6
    # grout swatches
    yy -= 2.5
    for k, (hx, lab) in enumerate((("#BFAA8B", "floor grout · sand #BFAA8B · CG2WA, 2 mm"),
                                   ("#E6DFD4", "Tile 1 grout · warm white #E6DFD4 · epoxy RG, 2 mm"))):
        fx = x + k * 74
        ax = fig.add_axes([fx * MM / fw, (yy - 6) * MM / fh, 6 * MM / fw, 6 * MM / fh])
        ax.add_patch(Rectangle((0, 0), 1, 1, fc=hx, ec=C["hair"], lw=0.6))
        ax.axis("off")
        fig.text((fx + 8) * MM / fw, (yy - 3) * MM / fh, lab, fontsize=6.0, va="center", family=MONO)
    # legend
    yy -= 13
    items = [(T2_FILL, None, "whole or cut of 1/3 or more"), (NARROW_FILL, None, "narrow cut in view"),
             (HIDDEN_FILL, "////", "under units / plinth"), (T1_FILL, None, "Tile 1")]
    for k, (fc, h, lab) in enumerate(items):
        fx = x + k * 37
        ax = fig.add_axes([fx * MM / fw, (yy - 5) * MM / fh, 7 * MM / fw, 5 * MM / fh])
        ax.add_patch(Rectangle((0, 0), 1, 1, fc=fc, ec=JOINT_T2, lw=0.6, hatch=h))
        ax.axis("off")
        fig.text((fx + 9) * MM / fw, (yy - 2.5) * MM / fh, lab, fontsize=5.8, va="center")


def draw_option_b(fig):
    fw, fh = A2
    x, y = 182, 122
    fig.text(x * MM / fw, y * MM / fh, "Option B · running bond + flowing veins", family=SERIF, fontsize=12.5, va="bottom")
    ax = scaled_axes(fig, x, 50, (-0.1, 7.4), (-0.1, 5.65), 60, invert_y=True)
    room = Polygon(ksite.OUTLINE)
    for j, w0 in enumerate([0.02 + TILE_W * k for k in range(-1, 10)]):
        off = (j % 3) * 0.40
        for k in range(-2, 8):
            d0 = AXIS - 2.40 + TILE_L * k + off
            g = room.intersection(sbox(d0, w0, d0 + TILE_L, w0 + TILE_W))
            patch(ax, g, T2_FILL, ec=JOINT_T2, lw=0.35, z=2)
    patch(ax, room, "none", ec=C["wall"], lw=1.2, z=5)
    ax.text(3.6, 5.62, "floor 1/3 running bond along d · 1:60", fontsize=5.0, family=MONO, ha="center", va="top")
    L = [
        "Long joints still sit on the worktop front and both island edges;",
        "the cross joints step 400, never 1/2 on 1200 tiles (bow → lippage).",
        "Livelier and more stone-like, but the room's axis is no longer",
        "drawn on the floor. Tile 1 laid in numbered sequence so the veins",
        "flow from tile to tile instead of mirroring: the fallback if the",
        "supplier has no book-match faces (T1).",
        "Why A: every joint answers a line of the room, and the calm floor",
        "lets the marble behind the hob and the sink be the event.",
    ]
    yy = 122 - 3.5
    for ln in L:
        fig.text((x + 128) * MM / fw, yy * MM / fh, ln, fontsize=5.9, va="top", color=C["ink"])
        yy -= 3.4


def tiles():
    O = objects()
    F = floor_data(O)
    R = wall_regions(O)
    Q = quantities(F, R)
    fig = plt.figure(figsize=A2)
    kdraw.title_block(fig, "Tile layout", "North Lantern · Tile 2 on the floor, Tile 1 on the walls · joints, grout, book-matching, "
                      "quantities +10 % · regions read from kitchen-design.glb", "SHEET 03 · TILES · 1:30 / 1:20 @ A2",
                      note="Tile 1 size ASSUMED 60 × 120 (T1, owner accepted); book-match faces unconfirmed. Sizes in mm on the "
                           "drawings, areas in sq m. Frame: d from the hall-side wall, w from the window wall.")
    draw_floor(fig, O, F)
    fig.text(320 * MM / A2[0], 362 * MM / A2[1], "Walls · Tile 1", family=SERIF, fontsize=17, va="bottom")
    fig.text(320 * MM / A2[0], 355 * MM / A2[1], "white marble-look porcelain, warm gold veins, polished · laid flat, 1200 along "
             "the wall · size ASSUMED 60 × 120 · 1:30", fontsize=7.6, color=C["muted"], va="bottom")
    draw_walls(fig, R)
    draw_details(fig, R)
    draw_quantities(fig, Q)
    draw_notes(fig, F)
    draw_option_b(fig)
    save(fig, "tile-layout", dpi=170)
    return Q


if __name__ == "__main__":
    q = tiles()
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in q.items()})
