"""
Construction drawings for the North Lantern kitchen, measured from kitchen-design.glb itself.

  py -3.14 drawings.py [plan] [elev] [tiles] [light] [board]      (no argument = all)

Writes into claude-design/:
  plan.pdf + plan.png            clearances, triangle, landings, door 4 -> door H path, every door / drawer / appliance swing,
                                 beams dashed, overhead units dashed, and the door-H sight-line proof (3D ray-cast)
  elevations.pdf (+ drawings/)   every wall and both island faces: 2.35 line, windows, B4, hood/duct, service points
  tile-layout.pdf + .png         Tile 1 and Tile 2 setting-out, joints, book-match, quantities +10%, an alternative
  drawings/lighting-plan.png     circuits and fittings (L1-L11)
  materials-board.png            the palette with real-world finishes
Frame: d along the window wall from the hall-side wall, w out from the window wall, z up.
"""
from __future__ import annotations
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Polygon, MultiPoint, LineString, box as sbox
from shapely.ops import unary_union

import kdraw
from kdraw import C, SERIF, SANS, MONO, plt, rect, dim
from matplotlib.patches import Polygon as MPoly, Rectangle, Arc, Circle, FancyArrowPatch
from matplotlib.backends.backend_pdf import PdfPages
import ksite
import kcheck
import check_rules as cr

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
OUTD = DESIGN / "drawings"
D = json.loads((TOOLS / "_build" / "design.json").read_text(encoding="utf-8"))
CHK = json.loads((TOOLS / "_build" / "checks.json").read_text(encoding="utf-8"))
A2 = (23.386, 16.535)
A3 = (16.535, 11.693)
MM = 1 / 25.4

# finish colours for drawings (flat versions of the GLB materials)
MATC = {
    "taupe_matt": "#8A715C", "taupe_plinth": "#5E4D3F", "cream_gloss": "#E6D7C1", "cream_plaster": "#E9DCC8",
    "stone_edge": "#EAE2D5", "stone_top": "#EAE2D5", "tile1_marble": "#F1ECE4", "tile2_lyra": "#D8C8B0",
    "limewash": "#EFE8DD", "bronze_brushed": "#9C7A4F", "bronze_dark": "#4A3B2E", "glass_reeded": "#F1E3C8",
    "glass_clear": "#DDE7E6", "glass_amber": "#F0DDBF", "appliance_champ": "#D7C9B2", "appliance_glass": "#2E2722",
    "hob_glass": "#3A322B", "cast_iron": "#2B2622", "sink_bronze": "#8C7050", "leather_cognac": "#7A5C44",
    "oak_board": "#A88560", "ceramic_cream": "#F1E9DC", "ceramic_taupe": "#A69078", "leaf_green": "#6B7B52",
    "olive_green": "#7F8A64", "lemon": "#E2BF4A", "canvas_horizon": "#D9C7AE", "canvas_art": "#D9C5A8",
    "light_warm": "#FFE3B0", "light_glow": "#FFD99A", "light_diffuser": "#FFEBC8",
    "walnut": "#5E4331", "velvet_seat": "#D9CBB4", "velvet_sand": "#BFA587", "velvet_cream": "#E6DCCB",
}
SWING = "#9C7A4F"


def mat(o):
    m = getattr(o.mesh.visual, "material", None)
    return getattr(m, "name", "") or ""


_O = None


def objects():
    global _O
    if _O is None:
        _O = cr.load(cr.GLB)
    return _O


def chk(rule_start):
    for c in CHK["checks"]:
        if c["rule"].startswith(rule_start):
            return c
    raise KeyError(rule_start)


def save(fig, stem, png=True, dpi=200, where=DESIGN):
    where.mkdir(parents=True, exist_ok=True)
    fig.savefig(where / f"{stem}.pdf")
    if png:
        fig.savefig(where / f"{stem}.png", dpi=dpi)
    plt.close(fig)
    print("wrote", where / f"{stem}.pdf", "+ png" if png else "")


def scaled_axes(fig, x0_mm, y0_mm, xlim, ylim, scale, invert_y=False, invert_x=False):
    """Axes placed in mm on the sheet, drawn at 1:scale (data in metres)."""
    fw, fh = fig.get_size_inches() / MM
    w_mm = (xlim[1] - xlim[0]) * 1000 / scale
    h_mm = (ylim[1] - ylim[0]) * 1000 / scale
    ax = fig.add_axes([x0_mm / fw, y0_mm / fh, w_mm / fw, h_mm / fh])
    ax.set_xlim(*(xlim[::-1] if invert_x else xlim))
    ax.set_ylim(*(ylim[::-1] if invert_y else ylim))
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def scale_bar(ax, x, y, scale_txt, length=2.0, h=0.06):
    for i in range(int(length / 0.5)):
        ax.add_patch(Rectangle((x + i * 0.5, y), 0.5, h, fc=C["ink"] if i % 2 == 0 else C["paper"], ec=C["ink"], lw=0.5, zorder=30))
    for i in range(int(length) + 1):
        ax.text(x + i, y - 0.06, f"{i}", ha="center", va="bottom" if ax.yaxis_inverted() else "top", fontsize=6.5, family=MONO)
    ax.text(x + length + 0.15, y + h / 2, f"m   {scale_txt}", ha="left", va="center", fontsize=6.5, family=MONO)


def note_box(fig, x, y, lines, w=None, fs=7.6, lh=1.55, title=None, title_fs=11):
    """Plain text column in figure fraction coordinates; lines may be (text, style) tuples."""
    yy = y
    if title:
        fig.text(x, yy, title, family=SERIF, fontsize=title_fs, va="top")
        yy -= 0.026 * title_fs / 11
    for ln in lines:
        if isinstance(ln, tuple):
            t, st = ln
        else:
            t, st = ln, ""
        kw = dict(fontsize=fs, va="top", color=C["ink"])
        if st == "mono":
            kw.update(family=MONO, fontsize=fs - 0.6)
        elif st == "muted":
            kw.update(color=C["muted"])
        elif st == "bold":
            kw.update(weight="bold")
        fig.text(x, yy, t, **kw)
        yy -= 0.0105 * lh * fs / 7.6
    return yy


# ------------------------------------------------------------------------------------------------
# shell in plan (adapted from kdraw.draw_shell; door 4 drawn as an opening in its own wall)
# ------------------------------------------------------------------------------------------------
def shell_plan(ax, beams=True):
    wc = C["wall"]
    W = ksite.WALLS
    walls = []
    for name, (d0, d1, w0, w1) in W.items():
        if name == "door_h_wall_head":
            continue
        walls.append(sbox(d0, w0, d1, w1))
    shape = unary_union(walls)
    # openings
    o4 = ksite.DOOR_4
    shape = shape.difference(sbox(5.25 - 0.001, o4["w0"], 5.49, o4["w1"] + 0.001))
    shape = shape.difference(sbox(-0.25, 4.26, 0.30, 5.55))          # door H (wall only above its 2.35 head)
    for wd in (ksite.WINDOW_BIG, ksite.WINDOW_SLOT):
        shape = shape.difference(sbox(wd["d0"], -0.25, wd["d1"], 0.0))
    shape = shape.intersection(sbox(-0.6, -0.6, 7.75, 6.0))
    for g in getattr(shape, "geoms", [shape]):
        ax.add_patch(MPoly(np.asarray(g.exterior.coords), closed=True, fc=wc, ec=wc, lw=0.4, zorder=40))
    # windows: frame lines + glass
    for wd in (ksite.WINDOW_BIG, ksite.WINDOW_SLOT):
        for yy in (-0.105, -0.135):
            ax.plot([wd["d0"], wd["d1"]], [yy, yy], color=C["blue"], lw=0.9, zorder=41)
        ax.plot([wd["d0"], wd["d1"]], [-0.24, -0.24], color=wc, lw=0.6, zorder=41)
        ax.plot([wd["d0"], wd["d1"]], [0, 0], color=wc, lw=0.35, ls=(0, (2, 2)), zorder=41)
    # door head line over door H (wall above 2.35)
    ax.plot([0.06, 0.06], [4.26, 5.55], color=wc, lw=0.5, ls=(0, (6, 3)), zorder=41)
    ax.plot([0.30, 0.30], [4.26, 5.55], color=wc, lw=0.5, ls=(0, (6, 3)), zorder=41)
    ax.plot([5.25, 5.25], [o4["w0"], o4["w1"]], color=wc, lw=0.5, ls=(0, (6, 3)), zorder=41)
    ax.plot([5.49, 5.49], [o4["w0"], o4["w1"]], color=wc, lw=0.5, ls=(0, (6, 3)), zorder=41)
    if beams:
        for key in ("B4", "B2_corridor", "B6_stub"):
            d0, d1, w0, w1, bz, _ = ksite.BEAMS[key]
            ax.add_patch(Rectangle((d0, w0), d1 - d0, w1 - w0, fc="none", ec=C["ink"], lw=0.75, ls=(0, (5, 3)), zorder=34))


def door_zones(ax):
    """The two existing doors: leaf size and swing zone (hinge side not given, so both hands are drawn)."""
    oh, o4 = ksite.DOOR_H, ksite.DOOR_4
    L = 1.29
    for hinge_w, a0, a1 in ((oh["w0"], 0, 90), (oh["w1"], 270, 360)):
        ax.add_patch(Arc((0.30, hinge_w), 2 * L, 2 * L, theta1=a0, theta2=a1, color=C["muted"], lw=0.5, ls=(0, (3, 2)), zorder=33))
    ax.add_patch(Rectangle((0.30, oh["w0"]), L, oh["w1"] - oh["w0"], fc="none", ec=C["muted"], lw=0.4, ls=(0, (1, 2)), zorder=33))
    L4 = 1.21
    for hinge_w, a0, a1 in ((o4["w0"], 90, 180), (o4["w1"], 180, 270)):
        ax.add_patch(Arc((5.25, hinge_w), 2 * L4, 2 * L4, theta1=a0, theta2=a1, color=C["muted"], lw=0.5, ls=(0, (3, 2)), zorder=33))
    ax.add_patch(Rectangle((5.25 - L4, o4["w0"]), L4, o4["w1"] - o4["w0"], fc="none", ec=C["muted"], lw=0.4, ls=(0, (1, 2)), zorder=33))
    bb = dict(fc=C["paper"], ec="none", pad=0.5, alpha=0.85)
    ax.text(0.50, 5.47, "DOOR H  1.29 × 2.35\nswing zone kept clear\n(either hand, A4)", fontsize=5.6, family=MONO, color=C["muted"],
            va="bottom", zorder=35, bbox=bb)
    ax.text(5.05, 5.47, "DOOR 4  1.21 × 2.12\nswing zone kept clear", fontsize=5.6, family=MONO, color=C["muted"], va="bottom", ha="right",
            zorder=35, bbox=bb)


def fp_patch(ax, geom, fc, ec=None, lw=0.5, z=10, alpha=1.0, ls="-", hatch=None):
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty or g.geom_type != "Polygon":
            continue
        ax.add_patch(MPoly(np.asarray(g.exterior.coords), closed=True, fc=fc, ec=ec or C["ink"], lw=lw, zorder=z, alpha=alpha, ls=ls,
                           hatch=hatch))


# ------------------------------------------------------------------------------------------------
# sight lines from the hall through door H, for the drawing (same rays as check_rules.los)
# ------------------------------------------------------------------------------------------------
def sight_rays(O, tgt, n_show=260, seed=4):
    import trimesh
    occ_objs = [o for o in O.values() if o.cat in ("base", "tall", "worktop", "island", "wallcab", "hood", "screen", "plinth", "appliance")
                and not o.name.startswith("screen_glass")]
    occ = trimesh.util.concatenate([o.mesh for o in occ_objs] + [kcheck.shell_occluders()])
    eyes = kcheck.eye_points()
    ds = np.linspace(tgt.d0 + 0.03, tgt.d1 - 0.03, 6)
    ws = np.linspace(tgt.w0 + 0.03, tgt.w1 - 0.03, 5)
    Dg, Wg = np.meshgrid(ds, ws)
    T = np.c_[Dg.ravel(), Wg.ravel(), np.full(Dg.size, max(tgt.z1, cr.WT) + 0.01)]
    O_ = np.repeat(eyes, len(T), axis=0)
    P = np.tile(T, (len(eyes), 1))
    V = P - O_
    keep = np.ones(len(O_), bool)
    for plane in (0.06, 0.30):
        crosses = (O_[:, 0] < plane) & (P[:, 0] > plane)
        t = np.where(crosses, (plane - O_[:, 0]) / np.where(V[:, 0] == 0, 1e-9, V[:, 0]), 0)
        wq, zq = O_[:, 1] + t * V[:, 1], O_[:, 2] + t * V[:, 2]
        keep &= np.where(crosses, (wq >= 4.26) & (wq <= 5.55) & (zq <= 2.35), True)
    O_, P, V = O_[keep], P[keep], V[keep]
    dist = np.linalg.norm(V, axis=1)
    dirs = V / dist[:, None]
    locs, idx, _ = occ.ray.intersects_location(O_, dirs, multiple_hits=False)
    hit = P.copy()
    hit[idx] = locs
    vis = np.ones(len(O_), bool)
    hd = np.linalg.norm(locs - O_[idx], axis=1)
    vis[idx[hd < dist[idx] - 0.015]] = False
    # only rays that actually pass the door opening into the kitchen (their hit lies inside the room)
    inside = shapely.contains_xy(cr.OUTLINE.buffer(0.02), hit[:, 0], hit[:, 1]) & (hit[:, 0] > 0.295) & (hit[:, 1] < 5.53)   # not on the corridor wall's own face
    sel = np.where(inside | vis)[0]
    rng = np.random.default_rng(seed)
    show = rng.choice(sel, size=min(n_show, len(sel)), replace=False) if len(sel) else sel
    return O_[show], hit[show], int(vis.sum()), int(len(sel))


# ------------------------------------------------------------------------------------------------
# PLAN
# ------------------------------------------------------------------------------------------------
def plan():
    O = objects()
    FR = cr.fronts(O)
    fig = plt.figure(figsize=A2)
    kdraw.title_block(fig, "Plan", "North Lantern · plan cut at 1.20 m, everything above drawn dashed · clearances, work triangle, "
                      "landings, door 4 → door H path, every swing, beams, and the door-H sight-line proof", "SHEET 01 · PLAN · 1:25 @ A2")
    xlim, ylim = (-1.55, 8.05), (-0.85, 6.25)
    ax = scaled_axes(fig, 22, 60, xlim, ylim, 25, invert_y=True)

    # floor tile joints (faint) and the bronze inlay
    room = cr.OUTLINE
    for k in range(-1, 7):
        x = 1.06 + 1.20 * k
        seg = LineString([(x, -0.1), (x, 5.7)]).intersection(room)
        for g in getattr(seg, "geoms", [seg]):
            if not g.is_empty:
                ax.plot(*g.xy, color=C["hair"], lw=0.35, zorder=1)
    for k in range(0, 10):
        y = 0.02 + 0.60 * k
        seg = LineString([(-0.1, y), (7.4, y)]).intersection(room)
        for g in getattr(seg, "geoms", [seg]):
            if not g.is_empty:
                ax.plot(*g.xy, color=C["hair"], lw=0.35, zorder=1)
    rect(ax, 5.135, 5.155, 0.54, 5.55, fc=C["bronze"], ec=C["bronze"], lw=0.3, z=3)

    # path band door 4 -> door H (0.90 band from the check)
    band = kcheck.TRAFFIC.buffer(0.45, cap_style=2).intersection(cr.OUTLINE)
    ax.add_patch(MPoly(np.asarray(band.exterior.coords), closed=True, fc="#E9DFCF", ec="none", zorder=2, alpha=0.9))
    tc = list(kcheck.TRAFFIC.coords)
    walk = LineString(tc)
    tip = walk.interpolate(walk.length - 0.25)
    pre = walk.interpolate(walk.length - 0.55)
    keep = LineString([walk.interpolate(t) for t in np.linspace(0.20, walk.length - 0.40, 60)])
    ax.plot(*keep.xy, color=C["muted"], lw=0.8, zorder=4)
    ax.add_patch(FancyArrowPatch((pre.x, pre.y), (tip.x, tip.y), arrowstyle="-|>,head_length=6,head_width=3", color=C["muted"], lw=0.8,
                                 zorder=4, mutation_scale=1.6))
    ax.text(2.75, 4.40, "DOOR 4 → DOOR H  ·  0.90 m band clear, bending in front of the bench", fontsize=6.2, family=MONO,
            color=C["muted"], ha="center", va="bottom", zorder=5)

    shell_plan(ax)
    door_zones(ax)

    # ---- objects at or below the cut (filled) ----
    def F(prefix=None, cat=None, pred=None):
        return [o for o in O.values() if (prefix is None or o.name.startswith(prefix)) and (cat is None or o.cat == cat)
                and (pred is None or pred(o))]

    def union(objs):
        return unary_union([o.fp for o in objs])

    # base runs under the worktops (hidden by the worktops; drawn only where no worktop covers)
    for o in F("tall_end_wall_01") + F("tall_hall_wall_01") + F("tall_end_wall_fridge_panel"):
        if cr.is_part(o.name):
            continue
        fp_patch(ax, o.fp, MATC["cream_gloss"] if "fridge_panel" in o.name else MATC["taupe_matt"], lw=0.5, z=12)
    # 1W bench sofa: walnut top, seat cushion and the loose cushions against the wall
    fp_patch(ax, O["bench_top"].fp, MATC["walnut"], lw=0.6, z=14)
    fp_patch(ax, O["bench_cushion_seat"].fp, MATC["velvet_seat"], ec=C["muted"], lw=0.4, z=15)
    for o in F("bench_pillow_"):
        fp_patch(ax, o.fp, MATC.get(mat(o), MATC["velvet_sand"]), ec=C["muted"], lw=0.4, z=16)
    for nm in ("fridge_F1_body", "fridge_F2_body"):
        fp_patch(ax, O[nm].fp, "#E7DCCB", lw=0.5, z=11)
    for o in F("fridge_", pred=lambda o: "_door_" in o.name):
        fp_patch(ax, o.fp, MATC["appliance_champ"], lw=0.5, z=12)
    # worktops
    for nm in ("worktop_window_wall", "worktop_hall_wall", "worktop_end_wall"):
        fp_patch(ax, O[nm].fp, MATC["stone_top"], lw=0.7, z=14)
    # screen
    sc = union(F("screen_core") + F("screen_top") + F("screen_base"))
    fp_patch(ax, O["screen_top"].fp, MATC["taupe_matt"], lw=0.7, z=14)
    fp_patch(ax, sbox(0.64, D["screen"]["w0"] - 0.01, 1.04, 3.81), "#F1ECE4", lw=0.4, z=15)          # niche lined in Tile 1
    rect(ax, 0.04, 0.95, 4.150, 4.19, fc=MATC["glass_reeded"], ec=C["bronze"], lw=0.4, z=15)
    for k in range(0, 46):
        x = 0.045 + k * 0.02
        ax.plot([x, x], [4.155, 4.188], color=C["bronze"], lw=0.15, zorder=16)
    # island: body dashed under the slab, slab filled
    isl = O["island_top"]
    fp_patch(ax, isl.fp, MATC["stone_top"], lw=0.9, z=14)
    fp_patch(ax, union(F("island_flutes") + [O["island_body"]]), "none", ec=C["muted"], lw=0.5, z=15, ls=(0, (3, 2)))
    # stools
    for o in F("stool_", pred=lambda o: o.name.endswith("_seat")):
        cx, cy = (o.d0 + o.d1) / 2, (o.w0 + o.w1) / 2
        ax.add_patch(Circle((cx, cy), (o.d1 - o.d0) / 2, fc=MATC["leather_cognac"], ec=C["ink"], lw=0.5, zorder=16))
        ax.add_patch(Circle((cx, cy), (o.d1 - o.d0) / 2 - 0.05, fc="none", ec="#9B7B60", lw=0.4, zorder=16))
    # hob, sink, tap
    hob = O["hob_gas_75"]
    fp_patch(ax, hob.fp, MATC["hob_glass"], lw=0.5, z=17)
    for o in F("hob_burner_"):
        cx, cy = (o.d0 + o.d1) / 2, (o.w0 + o.w1) / 2
        ax.add_patch(Circle((cx, cy), (o.d1 - o.d0) / 2 + 0.02, fc="none", ec="#C9B79E", lw=0.6, zorder=18))
    sb = D["sink_bowl"]
    ax.add_patch(MPoly(np.asarray(Polygon([(sb["d0"], sb["w0"]), (sb["d1"], sb["w0"]), (sb["d1"], sb["w1"]), (sb["d0"], sb["w1"])])
                                  .buffer(-0.03).buffer(0.03).exterior.coords), closed=True, fc=MATC["sink_bronze"], ec=C["ink"], lw=0.5,
                       zorder=17))
    tap = [o for o in O.values() if o.name.startswith("tap_")]
    if tap:
        fp_patch(ax, union(tap), C["bronze"], lw=0.4, z=18)
    # end-wall counter items (coffee machine)
    fp_patch(ax, O["decor_coffee_machine"].fp, MATC["appliance_champ"], lw=0.4, z=17)

    # ---- above the cut: dashed ----
    for o in F("wallcab_window_wall_", pred=lambda o: o.name.count("_") == 3):
        fp_patch(ax, o.fp, "none", ec=C["ink"], lw=0.6, z=30, ls=(0, (4, 2.5)))
    fp_patch(ax, O["hood_mantel"].fp, "none", ec=C["ink"], lw=0.7, z=30, ls=(0, (4, 2.5)))
    for o in F("shelf_hood_", pred=lambda o: o.name.endswith("_1")):
        fp_patch(ax, o.fp, "none", ec=C["ink"], lw=0.5, z=30, ls=(0, (4, 2.5)))
    fp_patch(ax, O["tall_end_wall_fridge_bridge_1"].fp, "none", ec=C["muted"], lw=0.4, z=30, ls=(0, (2, 2)))
    fp_patch(ax, O["tall_end_wall_fridge_bridge_2"].fp, "none", ec=C["muted"], lw=0.4, z=30, ls=(0, (2, 2)))
    ll = D["light_line"]
    rect(ax, ll["d0"], ll["d1"], ll["w0"], ll["w1"], fc="#F3C77A", ec=C["bronze"], lw=0.4, z=35)
    for dd in D["pendants_d"]:
        ax.add_patch(Circle((dd, 2.42), 0.109, fc="none", ec=C["ink"], lw=0.6, ls=(0, (2, 1.5)), zorder=31))
    # duct hole and service points
    ax.add_patch(Circle((ksite.GAS_POINT["d"], -0.03), 0.06, fc="none", ec=C["red"], lw=0.8, zorder=45))
    ax.plot([ksite.GAS_POINT["d"]], [0.0], marker="s", ms=4, color=C["red"], zorder=46)
    ax.plot([0.0], [ksite.SINK_POINT["w"]], marker="o", ms=4.5, color=C["blue"], zorder=46)
    ax.text(ksite.GAS_POINT["d"], -0.33, "GAS POINT + DUCT HOLE\nd 1.80 ASSUMED (A1, A2)", ha="center", va="bottom", fontsize=5.8,
            family=MONO, color=C["red"], zorder=46)
    ax.text(-0.30, ksite.SINK_POINT["w"], "WATER\nw 2.15", ha="right", va="center", fontsize=5.8, family=MONO, color=C["blue"], zorder=46)

    # ---- swings ----
    for (label, unit, kind, swept, opened, z0, z1, app) in FR:
        if kind == "door":
            # quarter arc + open leaf
            fp_patch(ax, swept, "none", ec=SWING, lw=0.45, z=26, ls=(0, (2.5, 1.5)))
            fp_patch(ax, opened, SWING, ec=SWING, lw=0.3, z=27, alpha=0.8)
        elif kind in ("drawer", "drop"):
            fp_patch(ax, swept, SWING, ec=SWING, lw=0.4, z=25, alpha=0.10)
            fp_patch(ax, swept, "none", ec=SWING, lw=0.4, z=26, ls=(0, (1.5, 1.5)))

    # ---- work triangle ----
    tri = [(0.62, ksite.SINK_POINT["w"]), (1.80, 0.62), (2.26, 1.86)]
    ax.add_patch(MPoly(tri, closed=True, fc="#B4553A", ec="none", alpha=0.06, zorder=21))
    ax.add_patch(MPoly(tri, closed=True, fc="none", ec=C["red"], lw=1.0, ls=(0, (6, 2, 1, 2)), zorder=36))
    for p, lab, off in zip(tri, ("SINK", "HOB", "FRIDGE DRAWERS"), ((0.10, 0.05), (0.06, 0.13), (0.07, 0.10))):
        ax.plot(*p, marker="o", ms=4, color=C["red"], zorder=37)
        ax.text(p[0] + off[0], p[1] + off[1], lab, fontsize=6, family=MONO, color=C["red"], zorder=37, va="top",
                bbox=dict(fc=C["paper"], ec="none", pad=0.4, alpha=0.85))
    legs = chk("Work triangle legs")["measured"]
    for (a, b), txt in zip(((0, 1), (1, 2), (2, 0)), ("1.93", "1.32", "1.67")):
        mx, my = (tri[a][0] + tri[b][0]) / 2, (tri[a][1] + tri[b][1]) / 2
        ax.text(mx, my, txt, fontsize=6.6, family=MONO, color=C["red"], ha="center", va="center", zorder=38,
                bbox=dict(fc=C["paper"], ec=C["red"], lw=0.4, pad=0.8, boxstyle="round,pad=0.2"))

    # ---- landing zones ----
    land = [(0.62, 1.425, 0.0, 0.62, "HOB LANDING 0.80"), (2.175, 2.71, 0.0, 0.62, "0.54"),
            (0.0, 0.62, 0.62, 1.78, "SINK LANDING 1.16"), (0.0, 0.62, 2.52, 3.00, "0.48")]
    for d0, d1, w0, w1, txt in land:
        ax.add_patch(Rectangle((d0, w0), d1 - d0, w1 - w0, fc="none", ec=C["green"], lw=0.0, hatch="////", zorder=19, alpha=0.55))
    ax.text(1.02, 0.50, "HOB LANDING\n0.80", fontsize=5.6, family=MONO, color="#4F5E3F", ha="center", va="center", zorder=39)
    ax.text(2.44, 0.50, "0.54", fontsize=5.6, family=MONO, color="#4F5E3F", ha="center", va="center", zorder=39)
    ax.text(0.31, 1.15, "SINK\nLANDING\n1.16", fontsize=5.6, family=MONO, color="#4F5E3F", ha="center", va="center", zorder=39)
    ax.text(0.31, 2.76, "0.48", fontsize=5.6, family=MONO, color="#4F5E3F", ha="center", va="center", zorder=39)

    # ---- sight-line proof ----
    eyes, hits, nvis, ntot = sight_rays(O, hob)
    for e, h in zip(eyes, hits):
        ax.plot([max(e[0], -1.5), h[0]], [e[1] + (h[1] - e[1]) * ((max(e[0], -1.5) - e[0]) / max(h[0] - e[0], 1e-6)), h[1]],
                color="#B4553A", lw=0.25, alpha=0.35, zorder=29)
        ax.plot([h[0]], [h[1]], marker="o", ms=1.4, color="#B4553A", alpha=0.7, zorder=29)
    eyes2, hits2, nvis2, ntot2 = sight_rays(O, O["sink_undermount"], n_show=120, seed=7)
    for e, h in zip(eyes2, hits2):
        x0 = max(e[0], -1.5)
        y0 = e[1] + (h[1] - e[1]) * ((x0 - e[0]) / max(h[0] - e[0], 1e-6))
        ax.plot([x0, h[0]], [y0, h[1]], color=C["blue"], lw=0.25, alpha=0.35, zorder=29)
        ax.plot([h[0]], [h[1]], marker="o", ms=1.4, color=C["blue"], alpha=0.7, zorder=29)
    ax.text(-0.33, 4.05, "sight lines from\nthe big hall,\nall stopped by\nthe lantern core", fontsize=5.6, family=MONO,
            color="#B4553A", ha="right", va="bottom", zorder=46)
    ax.text(-1.0, 3.2, "BIG HALL", fontsize=9, family=SERIF, color=C["muted"], ha="center", rotation=90, zorder=46)

    # ---- clearances ----
    dkw = dict(fs=6.6, color=C["ink"])
    dim(ax, (4.70, 0.62), (4.70, 1.82), "1.20", off=0.0, **dkw)
    dim(ax, (0.62, 2.95), (1.84, 2.95), "1.22", off=0.0, **dkw)
    dim(ax, (5.08, 2.80), (6.49, 2.80), "1.41", off=0.0, **dkw)
    dim(ax, (2.53, 3.02), (2.53, O["bench_top"].w0), f"{O['bench_top'].w0 - 3.02:.2f} to bench", off=0.0, **dkw)
    dim(ax, (0.95, 4.19), (0.95, 5.55), "1.36", off=0.0, **dkw)
    from shapely.ops import nearest_points
    scr = unary_union([o.fp for o in F("screen_") if o.cat == "screen"])
    for other in (isl.fp, O["bench_top"].fp):
        pa, pb = nearest_points(scr, other)
        dim(ax, (pa.x, pa.y), (pb.x, pb.y), f"{pa.distance(pb):.2f}", off=0.0, **dkw)
    # overall + island setting-out
    dim(ax, (0.0, -0.62), (7.26, -0.62), "7.26", off=0.0, **dkw)
    dim(ax, (7.62, 0.0), (7.62, 4.02), "4.02", off=0.0, **dkw)
    dim(ax, (-0.45, 0.0), (-0.45, 4.19), "4.19", off=0.0, **dkw)
    dim(ax, (1.84, 1.62), (5.08, 1.62), "ISLAND 3.24", off=0.0, **dkw)
    dim(ax, (5.30, 1.82), (5.30, 3.02), "1.20", off=0.0, **dkw)
    dim(ax, (0.0, 3.48), (0.62, 3.48), "0.62", off=0.0, fs=5.8)
    ax.plot([3.46, 3.46], [-0.75, 4.95], color=C["bronze"], lw=0.6, ls=(0, (10, 3, 2, 3)), zorder=6)
    ax.text(3.58, 5.36, "WINDOW AXIS d 3.46", fontsize=5.6, family=MONO, color=C["bronze"], va="center", zorder=46)
    ax.text(5.15, 5.80, "BRONZE INLAY d 5.135-5.155", fontsize=5.6, family=MONO, color=C["bronze"], ha="center", va="top", zorder=46)

    # ---- module tags ----
    tag = dict(fontsize=5.6, family=MONO, color=C["paper"], ha="center", va="center", zorder=48)
    for u, a0, a1, kind in D["window_run"]:
        if kind != "filler":
            ax.text((a0 + a1) / 2, 0.75 if a0 < 6.6 else 0.47, f"W{u}", **{**tag, "color": C["muted"]})
    for u, a0, a1, kind in D["hall_run"]:
        if kind != "filler":
            ax.text(0.80, (a0 + a1) / 2, f"H{u}", **{**tag, "color": C["muted"]}, rotation=90)
    for u, a0, a1, kind in D["end_run"]:
        if kind != "filler":
            ax.text(6.50, (a0 + a1) / 2, f"E{u}", **{**tag, "color": C["muted"]}, rotation=90)
    for u, a0, a1, kind in D["island_run"]:
        if kind != "filler":
            ax.text((a0 + a1) / 2, 1.97, f"I{u}", **{**tag, "color": C["muted"]})
    ax.text(6.97, 1.07, "LARDER", **tag)
    ax.text(0.29, 3.17, "HEATER", **tag, rotation=90)
    ax.text(2.70, 5.43, "1W BENCH SOFA · seat 0.47", fontsize=5.4, family=MONO, color=C["ink"], ha="center", va="center", zorder=48,
            bbox=dict(fc=C["paper"], ec="none", pad=0.25, alpha=0.8))
    ax.text(6.85, 2.77, "F1", **{**tag, "color": C["ink"]})
    ax.text(6.85, 3.57, "F2", **{**tag, "color": C["ink"]})
    ax.text(0.62, 3.89, "LANTERN SCREEN", fontsize=5.6, family=MONO, color=C["paper"], ha="center", va="center", zorder=48)
    ax.text(0.84, 3.70, "niche", fontsize=5, family=MONO, color=C["muted"], ha="center", va="center", zorder=48)
    ax.text(3.46, 2.70, "ISLAND · 60 mm honed slab, R200 corners", fontsize=6.2, family=MONO, color=C["muted"], ha="center", zorder=48)
    ax.text(6.05, 0.20, "WALL CUPBOARDS OVER (1.51-2.35)", fontsize=5.4, family=MONO, color=C["ink"], ha="center", va="center",
            zorder=48, bbox=dict(fc=C["stone"], ec="none", pad=0.3))
    ax.text(1.80, 0.32, "HOOD OVER", fontsize=5.4, family=MONO, color=C["paper"], ha="center", va="center", zorder=48)
    ax.text(4.90, 0.12, "B4 OVER\nworst 2.78", fontsize=5.2, family=MONO, color=C["ink"], ha="right", va="top", zorder=48,
            bbox=dict(fc=C["stone"], ec="none", pad=0.3))
    ax.text(5.20, 3.98, "LIGHT LINE\nBESIDE B4", fontsize=5.2, family=MONO, color=C["bronze"], ha="left", va="bottom", zorder=48)
    ax.text(3.46, -0.30, "BIG WINDOW · herb trough on the sill", fontsize=5.8, family=MONO, color=C["blue"], ha="center", va="bottom",
            zorder=48)
    ax.text(6.325, -0.30, "SLOT WINDOW", fontsize=5.8, family=MONO, color=C["blue"], ha="center", va="bottom", zorder=48)
    ax.text(6.3, 4.65, "LOBBY / PASSAGE\n(not kitchen)", fontsize=7, family=SERIF, color=C["muted"], ha="center", va="center", zorder=48)
    ax.text(2.8, 6.02, "SITTING ROOM", fontsize=8, family=SERIF, color=C["muted"], ha="center", zorder=48)
    ax.text(2.70, 5.655, "painting over the bench, on its centre line", fontsize=5.2, family=MONO, color=C["paper"], ha="center",
            va="center", zorder=48)
    kdraw.north_arrow(ax, 7.75, 5.75, 0.4)
    scale_bar(ax, 5.6, 6.12, "1:25 at A2")

    # ---- right column ----
    x = 0.735
    yy = note_box(fig, x, 0.84, [], title="Legend", title_fs=13)
    leg = [(MATC["stone_top"], "Worktop / island slab, warm Calacatta-look stone"), (MATC["taupe_matt"], "Taupe matt (bases, tall units, screen, bench)"),
           (MATC["cream_gloss"], "Cream gloss (wall units, fridge housing)"), (MATC["appliance_champ"], "Fridge doors (assumed sizes, F1 / F2)"),
           (MATC["leather_cognac"], "Stools, cognac leather"), ("#F3C77A", "Light line beside B4"), (C["bronze"], "Bronze inlay in the floor"),
           (MATC["walnut"], "Bench top, oiled walnut; velvet cushions"), ("#E9DFCF", "Door 4 → door H path band (0.90)")]
    for i, (col, t) in enumerate(leg):
        fig.patches.append(Rectangle((x, yy - i * 0.0185 - 0.009), 0.012, 0.012, transform=fig.transFigure, fc=col, ec=C["ink"], lw=0.4))
        fig.text(x + 0.018, yy - i * 0.0185 - 0.003, t, fontsize=7.6, va="center")
    yy -= len(leg) * 0.0185 + 0.004
    lines = [("— — —  above the cut: wall units, hood, bridges, beams B4 / B2 / B6", ""),
             ("bronze arcs / boxes: every door swing (90°) and drawer travel (0.55)", ""),
             ("red: work triangle between front centres; green hatch: landings", ""),
             ("faint grid: Tile 2 floor joints (cross joint on the window axis)", "")]
    yy = note_box(fig, x, yy, lines, fs=7.3)
    yy -= 0.012
    def mv(start):
        return chk(start)["measured"]
    swing_n = mv("No front hits a fixed object").split(" ")[0]
    hl = mv("Hob landing")
    meas = [
        ("Aisles", "hob side 1.20 · sink side 1.22 · fridges 1.41 · seat side " + mv("Seat side").split(" ")[0] + " to the bench"),
        ("Walkways", mv("Every other walkway").replace("window-wall run–island 1.20; hall-wall run–island 1.22; ", "")),
        ("Triangle", mv("Work triangle legs").replace(", ", " · ") + " · total " + mv("Work triangle total")),
        ("Landings", "hob " + hl.split(" ")[0] + " / " + hl.split("/ ")[1].split(" ")[0]
         + " · sink " + mv("Sink landing").replace(" ", "") + " · F1 0.90 end worktop · microwave drawer under the end worktop"),
        ("Island", "3.24 × 1.20, R200, overhang 0.348, 5 stools at 0.62"),
        ("Swings", f"{swing_n} fronts tested (incl. heater unit, larder leaves, bench): none hits a fixed object; "
                   "no appliance door hits another front when both are open"),
        ("Path", "door 4 → door H band bends to w 3.99-4.89 in front of the bench; clear; it crosses no triangle leg"),
        ("Bench", mv("Small bench sofa").split("; between")[0] + ", clear of both door swings"),
        ("Sight lines", f"ray-cast from the big hall through door H, eye 1.60: hob {nvis} of {ntot}, sink {nvis2} of {ntot2} "
                        f"rays reach; all stop on the lantern core"),
        ("Beams", "nothing enters B4 (worst 2.78), B2, B6; light line hangs beside B4"),
    ]
    yy = note_box(fig, x, yy, [], title="Measured from the model", title_fs=13)
    for k, v in meas:
        fig.text(x, yy, k.upper(), fontsize=6.4, family=MONO, color=C["muted"], va="top")
        import textwrap
        wrapped = textwrap.wrap(v, 58)
        for j, ln in enumerate(wrapped):
            fig.text(x + 0.062, yy - j * 0.0128, ln, fontsize=7.4, va="top")
        yy -= 0.0128 * len(wrapped) + 0.006
    yy -= 0.010
    asum = [("A1  gas point at d 1.80 along the window wall (not in any file)", ""),
            ("A2  duct hole Ø 11-14 cm on the gas axis at z 2.50", ""),
            ("A4  door leaves not drawn: zones kept clear for either hand", ""),
            ("F1 / F2  fridges 70×72×175 and 75×75×185 until models are chosen", ""),
            ("T1  Tile 1 is 60×120 (owner's recommended option)", ""),
            ("W1 / P1  heater up to 60 L in the 0.60 tall unit; pipe chase about w 3.3-3.5 (video)", "")]
    yy = note_box(fig, x, yy, asum, title="Open assumptions", title_fs=13, fs=7.3)
    fig.text(x, 0.05, f"checker: {CHK['passed']} PASS · {CHK['failed']} FAIL · {CHK['notes']} NOTE  (tools/check_rules.py)",
             fontsize=7.4, family=MONO, color=C["ink"])
    save(fig, "plan", dpi=170)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    which = set(sys.argv[1:]) or {"plan", "elev", "tiles", "light", "board"}
    if "plan" in which:
        plan()
    if "elev" in which:
        import drawings_elev
        drawings_elev.elevations()
    if "tiles" in which:
        import drawings_tiles
        print(drawings_tiles.tiles())
    if "light" in which:
        import drawings_light
        drawings_light.lighting()
    if "board" in which:
        import drawings_light
        drawings_light.board()
