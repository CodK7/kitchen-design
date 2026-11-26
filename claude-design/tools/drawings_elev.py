"""Elevations for the North Lantern kitchen (called from drawings.py: `py -3.14 drawings.py elev`)."""
from __future__ import annotations
import numpy as np
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union
from matplotlib.patches import Polygon as MPoly, Rectangle, Circle, FancyArrowPatch
from matplotlib.backends.backend_pdf import PdfPages

import kdraw
import ksite
from kdraw import C, SERIF, MONO, plt
from drawings import objects, mat, MATC, D, DESIGN, OUTD, A3, MM, scaled_axes

TOPC = "#9C7A4F"
JOINT = "#CDBFAE"


def tile_joints_wall(axis_name):
    """Tile 1 joints along a wall, same rules as build_design: book-matched on the gas axis and the water point."""
    if axis_name == "window":
        return sorted({round(1.80 + s * 1.20 * k, 3) for k in range(0, 7) for s in (1, -1)})
    if axis_name == "hall":
        return sorted({round(2.15 + s * 1.20 * k, 3) for k in range(0, 4) for s in (1, -1)})
    if axis_name == "end":
        return [round((D["end_w0"] + 2.37) / 2, 3)]          # one joint on the end counter's centre (build_design)
    return []


def proj_poly(o, xa):
    if o.name.startswith(("tile1_", "decor_art", "decor_painting", "decor_olive")):
        v = o.mesh.vertices
        X = v[:, 0] if xa == "d" else v[:, 1]
        tris = [Polygon(np.c_[X[f], v[f, 2]]) for f in o.mesh.faces]
        return unary_union([t.buffer(1e-5) for t in tris if t.area > 1e-9])
    v = o.mesh.vertices
    X = v[:, 0] if xa == "d" else (v[:, 0] + v[:, 1]) / 2 ** 0.5 if xa == "u" else v[:, 1]
    pts = np.unique(np.round(np.c_[X, v[:, 2]], 4), axis=0)
    h = MultiPoint([tuple(p) for p in pts]).convex_hull
    return h if h.geom_type == "Polygon" else h.buffer(0.002)


def obj_style(o):
    m = mat(o)
    if o.name.endswith("_lens") or o.name.startswith("finish_limewash") or o.name == "tile2_floor":
        return None
    if m.startswith("light_"):
        return dict(fc="#F6CF86", ec="#E0A955", lw=0.25, alpha=1.0)
    fc = MATC.get(m, "#CCCCCC") if m != "tile1_marble" else "#F8F5F0"
    if o.name.startswith("decor_olive"):
        return dict(fc="#8C9670", ec="none", lw=0, alpha=0.55)
    alpha = 0.55 if m.startswith("glass") else 1.0
    lw = 0.18 if (o.cat == "decor" or o.name.startswith("plant_")) else 0.32
    return dict(fc=fc, ec=C["ink"], lw=lw, alpha=alpha)


def draw_objects(ax, objs, xa, key):
    for o in sorted(objs, key=key):
        st = obj_style(o)
        if st is None:
            continue
        P = proj_poly(o, xa)
        for g in getattr(P, "geoms", [P]):
            if g.geom_type == "Polygon" and not g.is_empty:
                ax.add_patch(MPoly(np.asarray(g.exterior.coords), closed=True, zorder=10, **st))
        x0, z0, x1, z1 = P.bounds
        if "flutes" in o.name and x1 - x0 > 0.06:          # fluted faces: one line per flute
            for x in np.arange(x0 + 0.015, x1, 0.03):
                ax.plot([x, x], [z0 + 0.01, z1 - 0.01], color="#6E5A49", lw=0.18, zorder=11)


def poche(ax, x0, x1, z0, z1):
    ax.add_patch(Rectangle((min(x0, x1), z0), abs(x1 - x0), z1 - z0, fc=C["wall"], ec=C["wall"], lw=0.3, zorder=20))


def beam_section(ax, x0, x1, bottom, worst=None, label=None, top=3.20):
    ax.add_patch(Rectangle((min(x0, x1), bottom), abs(x1 - x0), top - bottom, fc="#A99A8A", ec=C["ink"], lw=0.5, hatch="xxxx", zorder=21))
    if worst is not None:
        ax.plot([x0 - 0.12, x1 + 0.12], [worst, worst], color=C["red"], lw=0.6, ls=(0, (3, 2)), zorder=22)
    if label:
        ax.text((x0 + x1) / 2, top + 0.16, label, ha="center", va="bottom", fontsize=5.4, family=MONO, color=C["ink"], zorder=22)


def window_op(ax, x0, x1, z0, z1, label=None):
    ax.add_patch(Rectangle((min(x0, x1), z0), abs(x1 - x0), z1 - z0, fc="#DCE6E6", ec=C["blue"], lw=0.8, zorder=2))
    ax.plot([x0, x1], [z0, z1], color=C["blue"], lw=0.25, alpha=0.5, zorder=2)
    ax.plot([x0, x1], [z1, z0], color=C["blue"], lw=0.25, alpha=0.5, zorder=2)
    if label:
        ax.text((x0 + x1) / 2, z1 - 0.06, label, ha="center", va="top", fontsize=5.6, family=MONO, color=C["blue"], zorder=3)


def common_lines(ax, xa0, xa1, label_x, ha="right"):
    ax.plot([xa0, xa1], [0, 0], color=C["ink"], lw=1.1, zorder=30)
    ax.plot([xa0, xa1], [2.35, 2.35], color=TOPC, lw=0.8, ls=(0, (8, 3, 2, 3)), zorder=29)
    if label_x is not None:
        ax.text(label_x, 2.37, "TOP LINE 2.35 · nothing above it but the hood/duct and lights", fontsize=5.4, family=MONO,
                color=TOPC, va="bottom", ha=ha, zorder=29)
    ax.add_patch(Rectangle((min(xa0, xa1), -0.12), abs(xa1 - xa0), 0.12, fc="#D9CFC2", ec="none", hatch="....", zorder=1))
    ax.add_patch(Rectangle((min(xa0, xa1), 3.20), abs(xa1 - xa0), 0.14, fc="#D9CFC2", ec="none", hatch="....", zorder=1))
    ax.plot([xa0, xa1], [3.20, 3.20], color=C["ink"], lw=0.9, zorder=30)


def height_ruler(ax, x, marks, to_left=True, inpoche=False):
    """Height marks; labels go visually left or right of the line, or sit inside a wall section (inpoche)."""
    if inpoche:
        for z, lab in marks:
            ax.plot([x - 0.10, x + 0.10], [z, z], color=C["paper"], lw=0.6, zorder=41)
            ax.text(x, z + 0.025, f"{z:.2f}", fontsize=4.6, family=MONO, va="bottom", ha="center", zorder=41, color=C["paper"])
        return
    sign = (-1 if to_left else 1) * (-1 if ax.xaxis_inverted() else 1)
    ax.plot([x, x], [0, 3.20], color=C["ink"], lw=0.4, zorder=40)
    for z, lab in marks:
        ax.plot([x - 0.04, x + 0.04], [z, z], color=C["ink"], lw=0.6, zorder=40)
        ax.text(x + sign * 0.07, z, f"{z:.2f} {lab}".strip(), fontsize=5.2, family=MONO, va="center",
                ha="right" if to_left else "left", zorder=40, color=C["ink"])


def chain(ax, items, z=-0.30, fs=5.0):
    xs = sorted({round(a, 3) for a0, a1, _ in items for a in (a0, a1)})
    ax.plot([xs[0], xs[-1]], [z, z], color=C["ink"], lw=0.4, zorder=40)
    for x in xs:
        ax.plot([x, x], [z - 0.035, z + 0.035], color=C["ink"], lw=0.6, zorder=40)
    for a0, a1, lab in items:
        w = abs(a1 - a0)
        if w >= 0.12:
            ax.text((a0 + a1) / 2, z + 0.03, f"{w * 1000:.0f}", fontsize=fs, family=MONO, ha="center", va="bottom", zorder=40)
        if lab:
            ax.text((a0 + a1) / 2, z - 0.05, lab, fontsize=fs - 0.4, family=MONO, ha="center", va="top", color=C["muted"], zorder=40)


def key_plan(fig, x_mm, y_mm, arrow, label, w_mm=30):
    s = w_mm / 7.8
    fw, fh = fig.get_size_inches() / MM
    ax = fig.add_axes([x_mm / fw, y_mm / fh, w_mm / fw, (6.0 * s) / fh])
    ax.set_xlim(-0.3, 7.5)
    ax.set_ylim(5.7, -0.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(MPoly(ksite.OUTLINE, closed=True, fc=C["stone"], ec=C["ink"], lw=0.6))
    isl = D["island_top"]
    ax.add_patch(Rectangle((isl[0], isl[1]), isl[2] - isl[0], isl[3] - isl[1], fc=C["hair"], ec="none"))
    ax.add_patch(FancyArrowPatch(arrow[0], arrow[1], arrowstyle="-|>,head_length=4,head_width=2.5", color=C["red"], lw=1.2,
                                 mutation_scale=1.5))
    ax.text(-0.3, 5.75, label, fontsize=5.5, family=MONO, ha="left", va="top", color=C["muted"])


def elevation(fig, x_mm, y_mm, xa, xlim, rev, sel, key, shell, title, sub, chain_items=None, notes=None, label_x=None,
              label_ha="right", zlim=(-0.55, 3.55)):
    O = objects()
    ax = scaled_axes(fig, x_mm, y_mm, xlim, zlim, 25, invert_x=rev)
    common_lines(ax, xlim[0] + 0.05, xlim[1] - 0.05, label_x, ha=label_ha)
    shell(ax)
    draw_objects(ax, [o for o in O.values() if sel(o)], xa, key)
    if chain_items:
        chain(ax, chain_items)
    for (x, z, t, kw) in notes or []:
        ax.text(x, z, t, **{**dict(fontsize=5.4, family=MONO, color=C["ink"], zorder=45), **kw})
    fw, fh = fig.get_size_inches() / MM
    hmm = (zlim[1] - zlim[0]) * 1000 / 25
    fig.text(x_mm / fw, (y_mm + hmm + 7) / fh, title, family=SERIF, fontsize=15, va="bottom")
    fig.text(x_mm / fw, (y_mm + hmm + 2.5) / fh, sub, fontsize=6.8, va="bottom", color=C["muted"])
    return ax


MARKS = [(0.0, ""), (0.15, "plinth"), (0.91, "worktop"), (1.00, "sills"), (1.51, "wall units"), (1.61, "hood"),
         (2.35, ""), (2.70, "hood top = window head"), (3.20, "ceiling")]


def elevations():
    OUTD.mkdir(exist_ok=True)
    pages = []

    # ---------------- 1: window wall ----------------
    fig = plt.figure(figsize=A3)
    kdraw.title_block(fig, "Elevations", "North Lantern · seen from inside the room · 1:25 at A3 · drawn from kitchen-design.glb",
                      "SHEET 02.1 · WINDOW WALL",
                      note="Heights above the finished floor in metres; module widths in mm. ASSUMED: gas point d 1.80 (A1), duct hole Ø (A2).")

    def shell_w(ax):
        ax.add_patch(Rectangle((0, 0), 7.26, 3.20, fc=C["lime"], ec="none", zorder=0))
        poche(ax, -0.24, 0.0, -0.12, 3.34)
        poche(ax, 7.26, 7.50, -0.12, 3.34)
        window_op(ax, 2.71, 4.21, 1.00, 2.70, "BIG WINDOW")
        window_op(ax, 5.725, 6.925, 1.00, 1.50)
        beam_section(ax, 4.91, 5.11, 2.85, worst=2.78, label="B4 (2.78-2.90)")
        ax.text(4.86, 2.76, "worst 2.78", fontsize=5.0, family=MONO, color=C["red"], va="top", ha="right", zorder=45)
        for x in tile_joints_wall("window"):
            for (a, b) in ((0.0, 1.30), (2.30, 2.71), (4.21, 5.725)):
                if a < x < b:
                    ax.plot([x, x], [0.91, 1.51], color=JOINT, lw=0.4, zorder=12)
        for x in (1.30, 1.80, 2.30):          # the vertical book-matched pair behind the hob (hidden above 1.61)
            ax.plot([x, x], [0.91, 1.61], color=JOINT, lw=0.4, zorder=12)

    skip_w = ("stool", "light_down", "light_pendant", "light_toe_island", "light_island", "inlay_",
              "light_toe_end", "light_toe_hall", "tall_end_wall_fridge", "light_line_B4_rod")
    sel_w = lambda o: o.w0 < 0.66 and o.cat not in ("island", "furniture") and not o.name.startswith(skip_w)
    run = [(a0, a1, f"W{u}" if k != "filler" else "") for u, a0, a1, k in D["window_run"]] + \
          [(D["tall_unit"]["d0"], D["tall_unit"]["d1"], "CORNER")]
    notes = [(1.80, 0.44, "GAS z 0.52\nd 1.80 ASSUMED (A1)", dict(ha="center", va="top", color=C["red"], fontsize=5.0)),
             (2.40, 2.50, "duct to the existing\nhole z 2.50 (A2)", dict(ha="left", va="center", color=C["red"], fontsize=5.0)),
             (6.325, 1.06, "slot window", dict(ha="center", va="bottom", color=C["blue"], fontsize=5.0)),
             (6.15, 2.95, "wall cupboards from B4 to the corner unit (owner's decision)\none lit glass display cabinet",
              dict(ha="center", va="bottom", color=C["muted"], fontsize=5.0)),
             (0.80, 2.42, "wall cupboards from the corner\nto the hood (owner, 2026-11-20)", dict(ha="center", va="bottom", color=C["muted"], fontsize=4.6)),
             (5.145, 2.62, "light line\nbeside B4", dict(ha="left", va="top", color=TOPC, fontsize=4.8)),
             (2.50, 2.92, "open shelves, lit underneath", dict(ha="center", va="bottom", color=C["muted"], fontsize=4.6))]
    ax = elevation(fig, 58, 62, "d", (-0.45, 7.75), False, sel_w, lambda o: (o.w1, o.w0), shell_w, "Window wall",
                   "looking north from the island · one Tile 1 course, book-matched on the gas axis · the hood stops at the window head",
                   chain_items=run, notes=notes, label_x=7.20)
    ax.plot([1.80], [0.52], marker="s", ms=4, color=C["red"], zorder=46)
    ax.add_patch(Circle((1.80, 2.50), 0.065, fc="none", ec=C["red"], lw=0.8, ls=(0, (2, 1)), zorder=46))
    ax.plot([3.46, 3.46], [-0.05, 3.25], color=C["bronze"], lw=0.5, ls=(0, (10, 3, 2, 3)), zorder=44)
    ax.text(3.50, 3.05, "window axis d 3.46", fontsize=5.0, family=MONO, color=C["bronze"], ha="left", va="bottom", zorder=45)
    height_ruler(ax, -0.36, MARKS, to_left=True)
    key_plan(fig, 372, 238, ((3.46, 3.6), (3.46, 1.0)), "view")
    pages.append(fig)

    # ---------------- 2: hall wall + end wall ----------------
    fig = plt.figure(figsize=A3)
    kdraw.title_block(fig, "Elevations", "North Lantern · seen from inside the room · 1:25 at A3", "SHEET 02.2 · HALL WALL + END WALL",
                      note="Heights above the finished floor in metres; module widths in mm. Water point fixed at w 2.15.")

    def shell_h(ax):
        ax.add_patch(Rectangle((0, 0), 4.19, 3.20, fc=C["lime"], ec="none", zorder=0))
        poche(ax, -0.24, 0.0, -0.12, 3.34)
        poche(ax, 4.19, 4.26, -0.12, 3.34)
        poche(ax, 4.26, 4.45, 2.35, 3.34)
        ax.text(4.36, 1.2, "DOOR H", rotation=90, fontsize=5.4, family=MONO, color=C["muted"], ha="center", va="center", zorder=45)
        for x in tile_joints_wall("hall"):
            if 0 < x < D["heater_unit"]["w0"]:
                ax.plot([x, x], [0.91, 1.51], color=JOINT, lw=0.4, zorder=12)

    skip_h = ("light_down", "light_pendant", "light_line", "inlay_", "light_toe_window", "light_up_wallcab_hood", "light_under_wallcab_hood",
              "decor_painting", "light_painting", "worktop_upstand", "plant_", "hood_", "tile1_splash_window", "worktop_window_wall",
              "light_hood")
    sel_h = lambda o: o.d0 < 0.70 and o.cat != "furniture" and not o.name.startswith(skip_h)
    runh = [(0.0, 0.62, "W01")] + [(a0, a1, f"H{u}" if k != "filler" else "") for u, a0, a1, k in D["hall_run"]] + \
           [(D["heater_unit"]["w0"], D["heater_unit"]["w1"], "HEATER"), (D["heater_unit"]["w1"], 4.19, "")]
    bbw = dict(fc=C["paper"], ec="none", pad=0.3, alpha=0.85)
    notes_h = [(1.95, 1.30, "WATER z 1.12\n(fixed, behind the tap)", dict(ha="right", va="bottom", color=C["blue"], fontsize=4.8, bbox=bbw)),
               (2.15, 0.52, "drain z 0.60", dict(ha="center", va="top", color=C["blue"], fontsize=4.6, bbox=bbw)),
               (3.30, 2.42, "water heater: both doors\nhinged on the door-H side,\nvent slot at the top",
                dict(ha="center", va="bottom", color=C["muted"], fontsize=4.4)),
               (1.50, 2.62, "wall cupboards over the sink run, lit underneath (owner)",
                dict(ha="center", va="bottom", color=C["muted"], fontsize=4.4))]
    ax = elevation(fig, 26, 62, "w", (-0.45, 4.50), True, sel_h, lambda o: (o.d1, o.d0), shell_h, "Hall-side wall",
                   "looking west · sink on the water point · dishwasher and bin either side · water-heater tall unit · wall cupboards over",
                   chain_items=runh, notes=notes_h, label_x=0.05, label_ha="right")
    for ww in (2.075, 2.225):
        ax.plot([ww], [1.12], marker="o", ms=3.0, color=C["blue"], zorder=46)
    ax.plot([2.15], [0.60], marker="o", ms=3.0, mfc="none", color=C["blue"], zorder=46)
    height_ruler(ax, -0.12, [(0.15, ""), (0.91, ""), (1.51, ""), (2.35, ""), (3.20, "")], inpoche=True)

    def shell_e(ax):
        ax.add_patch(Rectangle((0, 0), 4.02, 3.20, fc=C["lime"], ec="none", zorder=0))
        poche(ax, -0.24, 0.0, -0.12, 3.34)
        poche(ax, 4.02, 4.26, -0.12, 3.34)
        for x in tile_joints_wall("end"):
            for (a, b) in ((D["end_w0"], 2.37),):
                if a < x < b:
                    ax.plot([x, x], [0.91, 1.51], color=JOINT, lw=0.4, zorder=12)

    skip_e = ("light_down", "light_pendant", "light_line", "inlay_", "light_toe_window", "decor_painting", "light_painting",
              "plant_", "worktop_upstand", "tile1_splash_window", "tile1_slot", "trim_slot")
    sel_e = lambda o: o.d1 > 6.40 and o.cat != "furniture" and not o.name.startswith(skip_e)
    rune = [(0.0, D["tall_unit"]["w1"], "CORNER"), (D["tall_unit"]["w1"], D["end_w0"], "")] + [(a0, a1, f"E{u}" if k != "filler" else "") for u, a0, a1, k in D["end_run"]] + \
           [(2.37, 2.39, ""), (2.39, 3.15, "F1"), (3.15, 3.17, ""), (3.17, 4.00, "F2"), (4.00, 4.02, "")]
    notes_e = [(0.47, 2.40, "uplight", dict(ha="center", va="bottom", color=TOPC, fontsize=4.6)),
               (1.97, 2.40, "small cupboard over\nthe counter (owner)", dict(ha="center", va="bottom", color=C["muted"], fontsize=4.4)),
               (3.18, 2.40, "nothing over the fridges (owner)", dict(ha="center", va="bottom", color=C["muted"], fontsize=4.6)),
               (3.18, 2.62, "fridge sizes ASSUMED: 5 cm behind, 3 cm each side, 10 cm over", dict(ha="center", va="bottom", fontsize=4.6,
                                                                                            color=C["muted"]))]
    ax = elevation(fig, 228, 62, "w", (-0.45, 4.35), False, sel_e, lambda o: (-o.d0, -o.d1), shell_e, "End wall",
                   "looking east · triangular corner unit · microwave drawer + coffee counter, small cupboard over · fridges, open above",
                   chain_items=rune, notes=notes_e, label_x=None)
    height_ruler(ax, -0.12, [(0.15, ""), (0.91, ""), (1.51, ""), (2.35, ""), (3.20, "")], inpoche=True)
    key_plan(fig, 175, 240, ((2.0, 2.4), (0.5, 2.4)), "hall wall", w_mm=26)
    key_plan(fig, 375, 240, ((5.6, 2.0), (7.0, 2.0)), "end wall", w_mm=26)
    pages.append(fig)

    # ---------------- 3: south wall + the screen ----------------
    fig = plt.figure(figsize=A3)
    kdraw.title_block(fig, "Elevations", "North Lantern · the south wall and the corner unit · 1:25 at A3",
                      "SHEET 02.3 · SOUTH WALL + CORNER UNIT", note="Heights above the finished floor in metres.")

    def shell_s(ax):
        ax.add_patch(Rectangle((0.30, 0), 4.95, 3.20, fc=C["lime"], ec="none", zorder=0))
        poche(ax, 0.06, 0.30, 2.35, 3.34)
        poche(ax, 5.25, 5.49, 2.12, 3.34)
        beam_section(ax, 4.98, 5.18, 2.95, label="B2 2.95 (est.)")
        ax.text(0.18, 1.15, "DOOR H  1.29 × 2.35", rotation=90, fontsize=5.2, family=MONO, color=C["muted"], ha="center", va="center",
                zorder=45)
        ax.text(5.37, 1.05, "DOOR 4  1.21 × 2.12", rotation=90, fontsize=5.2, family=MONO, color=C["muted"], ha="center",
                va="center", zorder=45)
        ax.add_patch(Rectangle((5.135, -0.02), 0.02, 0.02, fc=C["bronze"], ec=C["bronze"], zorder=31))

    sel_s = lambda o: o.w1 > 5.0 and not o.name.startswith(("finish_", "tile2", "inlay_", "light_down"))
    bc = (D["bench"]["d0"] + D["bench"]["d1"]) / 2
    notes_s = [(bc, 2.02, "horizon painting 1.12 × 0.56 on the bench's centre line, picture light over",
                dict(ha="center", va="bottom", fontsize=5.0, color=C["muted"])),
               (bc, 0.98, "1W bench sofa · seat 0.47 · walnut top · velvet cushions · doors + 2 drawers",
                dict(ha="center", va="bottom", fontsize=4.8, color=C["muted"])),
               (5.145, 0.06, "bronze inlay", dict(ha="center", va="bottom", fontsize=4.6, color=C["bronze"]))]
    ax = elevation(fig, 22, 62, "d", (-0.10, 5.65), True, sel_s, lambda o: (-o.w0, -o.w1), shell_s, "South wall (corridor side)",
                   "looking south from the island · both doorways stay open · the owner's bench at 1W, the painting over it",
                   chain_items=[(0.30, D["bench"]["d0"], ""), (D["bench"]["d0"], D["bench"]["d1"], "bench"), (D["bench"]["d1"], 5.25, "")], notes=notes_s, label_x=0.45,
                   label_ha="right")
    height_ruler(ax, 5.60, [(0.0, ""), (0.47, "seat"), (1.205, ""), (1.795, ""), (2.12, "door 4"), (2.35, "door H"), (3.20, "")], to_left=True)

    # ---- the corner unit (owner 2026-11-20): seen square to its diagonal door, plus a plan detail ----
    tu = D["tall_unit"]
    u_of = lambda d, w: (d + w) / 2 ** 0.5
    u_side0, u_hinge, u_end = u_of(tu["d0"], tu["w0"]), u_of(*tu["hinge"]), u_of(tu["d1"], tu["w1"])

    def shell_cu(ax):
        ax.add_patch(Rectangle((u_side0 - 0.10, 0), u_end - u_side0 + 0.20, 3.20, fc="#EDE6DA", ec="none", zorder=0))

    sel_cu = lambda o: o.name.startswith(("tall_end_wall_01", "light_up_tall"))
    rank_cu = lambda o: (0 if o.name in ("tall_end_wall_01", "tall_end_wall_01_plinth") else 1 if "front" in o.name else 2, o.name)
    ax = elevation(fig, 262, 62, "u", (u_side0 - 0.30, u_end + 0.30), False, sel_cu, rank_cu, shell_cu, "Corner unit · front",
                   "looking north-east, square to the door", chain_items=[(u_side0, u_hinge, "side"), (u_hinge, u_end, "door")],
                   notes=[((u_hinge + u_end) / 2, 2.42, "uplight", dict(ha="center", fontsize=4.6, color=TOPC)),
                          (u_side0 + 0.02, 1.20, "side panel\nseen at 45°", dict(ha="left", va="center", fontsize=4.2, color=C["paper"])),
                          ((u_hinge + u_end) / 2, 0.83, "leaf 1\n0.15-1.51", dict(ha="center", va="center", fontsize=4.2, color=C["paper"])),
                          ((u_hinge + u_end) / 2, 1.93, "leaf 2\n1.51-2.35", dict(ha="center", va="center", fontsize=4.2, color=C["paper"]))])
    height_ruler(ax, u_end + 0.20, [(0.0, ""), (0.15, ""), (1.51, ""), (2.35, ""), (3.20, "")], to_left=False)

    # plan detail of the corner, 1:25
    O = objects()
    axp = scaled_axes(fig, 330, 140, (6.55, 7.50), (-0.20, 1.40), 25, invert_y=True)
    axp.add_patch(Rectangle((7.26, -0.20), 0.24, 1.60, fc=C["wall"], ec="none", zorder=20))
    axp.add_patch(Rectangle((6.55, -0.20), 0.95, 0.20, fc=C["wall"], ec="none", zorder=20))
    axp.add_patch(Rectangle((5.725, -0.20), 1.20, 0.20, fc="#DCE6E6", ec=C["blue"], lw=0.6, zorder=21))
    axp.text(6.70, -0.10, "slot window", fontsize=4.4, family=MONO, color=C["blue"], ha="center", va="center", zorder=22)
    for o in O.values():
        if o.name in ("worktop_window_wall", "worktop_end_wall"):
            axp.add_patch(MPoly(np.asarray(o.fp.exterior.coords), closed=True, fc=MATC["stone_top"], ec=C["ink"], lw=0.4, zorder=5))
    axp.add_patch(MPoly(np.asarray(tu["poly"]), closed=True, fc=MATC["taupe_matt"], ec=C["ink"], lw=0.7, zorder=10))
    hx, hy = tu["hinge"]
    L = tu["door"]
    a_open = 45 + tu.get("open_deg", 90)
    ang = np.radians(np.linspace(45, a_open, 40))
    axp.plot(hx + L * np.cos(ang), hy + L * np.sin(ang), color=C["bronze"], lw=0.5, ls=(0, (2.5, 1.5)), zorder=12)
    axp.plot([hx, hx + L * np.cos(np.radians(a_open))], [hy, hy + L * np.sin(np.radians(a_open))], color=C["bronze"], lw=1.2, zorder=12)
    axp.text(hx - 0.22, hy + 0.24, f"opens {tu.get('open_deg', 90)}°", fontsize=4.4, family=MONO, color=C["bronze"], ha="center", zorder=14)
    axp.plot([hx, tu["d1"]], [hy, tu["w1"]], color=C["ink"], lw=1.4, zorder=13)
    kdraw.dim(axp, (tu["d0"], 1.25), (tu["d1"], 1.25), f"{(tu['d1'] - tu['d0']) * 1000:.0f}", off=0.0, fs=4.6)
    kdraw.dim(axp, (7.40, 0.0), (7.40, tu["w1"]), f"{tu['w1'] * 1000:.0f}", off=0.0, fs=4.6)
    axp.text(7.12, 0.30, "CORNER\nUNIT", fontsize=4.4, family=MONO, color=C["paper"], ha="center", va="center", zorder=14)
    fwi, fhi = fig.get_size_inches() / MM
    fig.text(330 / fwi, 136 / fhi, f"door {L * 1000:.0f} on the diagonal, hinged on the\nwindow side 50 mm proud of the worktop,\n"
             f"so it folds back {tu.get('open_deg', 90)}° on wide-angle hinges.\nIts tip reaches w {tu['hinge'][1] + L:.3f}, so the end counter\nstarts at w {D['end_w0']:.2f}; "
             f"the {(D['end_w0'] - tu['w1']) * 100:.0f} cm between\nthem stays open above the plinth.",
             fontsize=5.0, family=MONO, color=C["muted"], ha="left", va="top", linespacing=1.4)
    fig.text(330 / fwi, (140 + 1.60 * 1000 / 25 + 2.5) / fhi, "Corner unit · plan", family=SERIF, fontsize=11, va="bottom")
    key_plan(fig, 375, 240, ((2.8, 3.9), (2.8, 5.3)), "south wall", w_mm=26)
    pages.append(fig)

    # ---------------- 4: island ----------------
    fig = plt.figure(figsize=A3)
    kdraw.title_block(fig, "Elevations", "North Lantern · the island, three faces · 1:25 at A3", "SHEET 02.4 · ISLAND",
                      note="Slab 60 mm honed stone with R200 corners; body fluted taupe matt, set back under a line of light.")
    isl_names = ("island_", "light_island", "light_toe_island", "light_pendant", "decor_board", "decor_bowl", "decor_lemon",
                 "decor_vase", "decor_olive")
    runi = [(a0, a1, f"I{u}" if k != "filler" else "") for u, a0, a1, k in D["island_run"]]
    nothing = lambda ax: None
    ax = elevation(fig, 22, 62, "d", (1.55, 5.35), True, lambda o: o.name.startswith(isl_names), lambda o: (-o.w0, -o.w1), nothing,
                   "Island · cooking face", "looking south from the hob: fridge drawers (triangle) + three deep drawer stacks",
                   chain_items=runi, label_x=5.30, label_ha="left")
    height_ruler(ax, 5.28, [(0.0, ""), (0.15, ""), (0.91, "top"), (1.66, "shades"), (2.35, ""), (3.20, "")], to_left=True)
    elevation(fig, 182, 62, "d", (1.55, 5.35), False, lambda o: o.name.startswith(isl_names + ("stool_",)), lambda o: (o.w1, o.w0),
              nothing, "Island · seat face", "looking north: five stools at 0.62, knee space 0.35", chain_items=[(1.84, 5.08, "slab")])
    ax = elevation(fig, 340, 62, "w", (1.55, 3.55), False,
                   lambda o: o.name.startswith(isl_names + ("stool_1_",)) and not o.name.startswith(("light_pendant_2", "light_pendant_3")),
                   lambda o: (-o.d0, -o.d1), nothing, "Island · hall end", "looking east", chain_items=[(1.82, 3.02, "")])
    kdraw.dim(ax, (2.672, 1.22), (3.02, 1.22), "348", off=0.0, fs=4.8)
    ax.text(2.85, 1.42, "knee overhang", fontsize=4.6, family=MONO, ha="center", va="bottom", color=C["muted"])
    pages.append(fig)

    with PdfPages(DESIGN / "elevations.pdf") as pdf:
        for i, f in enumerate(pages, 1):
            pdf.savefig(f)
            f.savefig(OUTD / f"elevation-{i}.png", dpi=150)
            plt.close(f)
    print("wrote", DESIGN / "elevations.pdf", "and", OUTD / "elevation-1..4.png")
