"""
North Lantern: build the kitchen design (all parts at real size, named clearly), export it and merge it
with the untouched shell.

  py -3.14 build_design.py            -> tools/_build/design.glb, tools/_build/design.json,
                                          claude-design/kitchen-design.glb (shell copied byte for byte)

Frame: d along the window wall from the hall-side wall face, w out from the window wall face, z up.
Everything keyed to the gas point is keyed to GAS_D (ASSUMPTION A1) so it can move in one place.
"""
from __future__ import annotations
import json
import math
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, box as sbox, Point
from shapely.ops import unary_union

import ksite
from kgeom import El, box, prism, cyl, sphere, surf, rrect, export_glb
from glb_merge import merge_glb, shell_identical
import mytextures
import trimesh


class MeshEl(El):
    """Element from a ready mesh in the kitchen frame (plants, curved parts)."""
    def mesh_local(self):
        return self.g["mesh"].copy()

    def footprint(self):
        b = self.g["mesh"].bounds
        return sbox(b[0][0], b[0][1], b[1][0], b[1][1])

    def zrange(self):
        b = self.g["mesh"].bounds
        return b[0][2], b[1][2]


def mesh_el(name, mat, cat, mesh, **kw):
    return MeshEl(name, "mesh", mat, cat, dict(mesh=mesh), **kw)


def leaf(center, length, width, yaw, pitch, rng=None):
    m = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
    m.apply_scale([length / 2, width / 2, width / 7])
    R = trimesh.transformations.euler_matrix(0, pitch, yaw, "sxyz")
    m.apply_transform(R)
    m.apply_translation(center)
    return m


def herb_clump(cx, cw, z0, rng, n=26, spread=0.055, height=0.15):
    parts = []
    for _ in range(n):
        h = z0 + 0.02 + rng.random() * height
        r = spread * rng.random() ** 0.7
        a = rng.random() * 2 * math.pi
        parts.append(leaf([cx + r * math.cos(a), cw + 0.6 * r * math.sin(a), h], 0.04 + 0.025 * rng.random(),
                          0.022 + 0.012 * rng.random(), a, -0.5 + rng.random()))
        # a stem to the soil
        parts.append(trimesh.creation.cylinder(radius=0.0018, sections=5, segment=[[cx + 0.3 * r * math.cos(a), cw, z0],
                                                                     [cx + r * math.cos(a), cw + 0.6 * r * math.sin(a), h]]))
    return trimesh.util.concatenate(parts)


def olive_branches(cx, cw, z0, rng, n_branch=6, height=0.62):
    """Arching olive branches: curved stems, slender silver-green leaves in pairs."""
    parts = []
    for b in range(n_branch):
        a = 2 * math.pi * b / n_branch + rng.random() * 0.6
        lean = 0.30 + 0.25 * rng.random()
        hgt = height * (0.7 + 0.4 * rng.random())
        prev = [cx, cw, z0 - 0.12]
        for k in range(1, 13):
            t = k / 12
            p = [cx + lean * hgt * math.cos(a) * t ** 1.6, cw + lean * hgt * math.sin(a) * t ** 1.6, z0 - 0.12 + hgt * t]
            parts.append(trimesh.creation.cylinder(radius=0.0028 * (1.2 - 0.6 * t), sections=6, segment=[prev, p]))
            if t > 0.3:
                for side in (-1, 1):
                    yaw = a + side * (1.0 + 0.4 * rng.random())
                    off = 0.028
                    parts.append(leaf([p[0] + off * math.cos(yaw), p[1] + off * math.sin(yaw), p[2] - 0.01], 0.065, 0.014,
                                      yaw, 0.35 + 0.35 * rng.random()))
            prev = p
    return trimesh.util.concatenate(parts)

def soft_box(size, r, puff=0.0, axis=2, sides=(1,), pinch=0.0):
    """Upholstery: a box with every edge rounded to r (centred on the origin), optionally domed (puff) on the
    faces normal to `axis`. Used for the bench's seat cushion and its scatter cushions."""
    H = np.array(size, float) / 2

    def coords(h):
        band = np.linspace(-h, -h + r, 6)
        mid = np.linspace(-h + r, h - r, 8)[1:-1]
        return np.concatenate([band, mid, -band[::-1]])

    C = [coords(h) for h in H]
    V, F, off = [], [], 0
    for ax in range(3):
        o = [i for i in range(3) if i != ax]
        for s in (-1, 1):
            U, W = np.meshgrid(C[o[0]], C[o[1]], indexing="ij")
            P = np.zeros(U.shape + (3,))
            P[..., ax], P[..., o[0]], P[..., o[1]] = s * H[ax], U, W
            idx = np.arange(U.size).reshape(U.shape) + off
            a, b, c, d = idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]
            F += [np.c_[a.ravel(), b.ravel(), c.ravel()], np.c_[a.ravel(), c.ravel(), d.ravel()]]
            V.append(P.reshape(-1, 3))
            off += U.size
    m = trimesh.Trimesh(np.vstack(V), np.vstack(F), process=True)
    m.fix_normals()
    p = m.vertices.copy()
    inner = H - r
    q = np.clip(p, -inner, inner)
    dv = p - q
    L = np.linalg.norm(dv, axis=1, keepdims=True)
    L[L == 0] = 1
    out = q + r * dv / L
    if puff:
        o = [i for i in range(3) if i != axis]
        f = np.clip(1 - (p[:, o[0]] / H[o[0]]) ** 2, 0, 1) * np.clip(1 - (p[:, o[1]] / H[o[1]]) ** 2, 0, 1)
        for s in sides:
            out[:, axis] += s * puff * f * np.clip((s * p[:, axis] - (H[axis] - r)) / r, 0, 1)
    if pinch:     # pillow silhouette: the sides draw in between the corners
        o = [i for i in range(3) if i != axis]
        u, v = out[:, o[0]].copy(), out[:, o[1]].copy()
        out[:, o[0]] = u * (1 - pinch * (1 - (v / H[o[1]]) ** 2))
        out[:, o[1]] = v * (1 - pinch * (1 - (u / H[o[0]]) ** 2))
    m.vertices = out
    return m


HERE = Path(__file__).resolve().parent
BUILD = HERE / "_build"
ROOT = HERE.parent                       # claude-design/
SHELL = HERE.parents[1] / "base-shell.glb"

# ------------------------------------------------------------------------------------------------
# key numbers
# ------------------------------------------------------------------------------------------------
GAS_D = 1.80                 # A1 ASSUMED: gas point / hob / hood / duct axis along the window wall
SINK_W = 2.15                # fixed water point on the hall wall
AXIS = 3.46                  # big window's centre: the room's main axis
PLINTH = 0.15                # plinth height (recessed 60 mm)
CARC = 0.87                  # carcass top
TOP = 0.91                   # worktop surface (40 mm stone)
TT = 0.04                    # worktop thickness
DEPTH = 0.60                 # base carcass + front
WT_DEPTH = 0.62              # worktop depth
TALL = 2.35                  # top line
WC_Z = (1.51, 2.35)          # wall cupboards: one Tile 1 course above the worktop, up to the top line
WC_DEPTH = 0.35
GAP = 0.003                  # shadow gap between fronts
ISLAND_TOP = rrect(1.84, 1.82, 5.08, 3.02, r=0.20)
ISLAND_SLAB = (0.85, 0.91)   # 60 mm slab
STOOLS_D = [2.22, 2.84, 3.46, 4.08, 4.70]
STOOL_W = 3.17
PENDANTS_D = [2.56, 3.46, 4.36]
F1 = dict(w0=2.42, w1=3.12, d0=6.49, d1=7.21, h=1.75, door_t=0.07, freezer=0.45)   # ASSUMED 70x72x175
F2 = dict(w0=3.20, w1=3.95, d0=6.46, d1=7.21, h=1.85, door_t=0.07, freezer=0.47)   # ASSUMED 75x75x185
HOUSING_FRONT = 6.56         # fridge housing panels flush with the fridge door backs
# owner's video (2026-11-20): a tall cabinet on the pipe chase beside door H with the water heater in a shorter
# compartment above it, both doors opening to the left; the far-end tall unit opens right and left (a pair)
TH = dict(w0=3.00, w1=3.60, d0=0.0, d1=0.60)          # water-heater tall unit, hall wall (pipe chase at w ~3.3-3.5)
TU = dict(w0=0.67, w1=1.47, d0=6.66, d1=7.26)         # double-door larder, end wall (50 mm hinge filler at w 0.62)
# owner's 1W spot: a small built-in bench sofa on the sitting-room wall between the two doors
BENCH = dict(d0=1.90, d1=3.50, w0=5.00, w1=5.55, plinth=0.06, carc=0.36, top=0.39, seat=0.47)   # seat 0.47, ~0.45 sat on
BENCH_C = (BENCH["d0"] + BENCH["d1"]) / 2
# decorative tiers each side of the hood (owner's video), stone, mirrored about the gas axis
SHELF = dict(depth=0.24, t=0.03, tops=(1.64, 1.95, 2.26), left=(0.92, 1.27), right=(2.33, 2.68))

# ------------------------------------------------------------------------------------------------
# materials (glTF PBR; Blender upgrades them by name for the renders)
# ------------------------------------------------------------------------------------------------
TEX = mytextures.build()
MATS = {
    "taupe_matt":      dict(hex="#8A715C", rough=0.78),
    "taupe_plinth":    dict(hex="#5E4D3F", rough=0.85),
    "cream_gloss":     dict(hex="#E6D7C1", rough=0.10),
    "cream_plaster":   dict(hex="#E9DCC8", rough=0.92),
    "stone_edge":      dict(hex="#EAE2D5", rough=0.35),
    "stone_top":       dict(tex=str(TEX["calacatta"]), rough=0.32),
    "tile1_marble":    dict(tex=str(TEX["tile1_h"]), rough=0.08),
    "tile2_lyra":      dict(tex=str(TEX["tile2_floor"]), rough=0.70),
    "limewash":        dict(hex="#EFE8DD", rough=0.95),
    "bronze_brushed":  dict(hex="#9C7A4F", metal=1.0, rough=0.38),
    "bronze_dark":     dict(hex="#4A3B2E", metal=1.0, rough=0.45),
    "glass_reeded":    dict(hex="#F1E3C8", alpha=0.45, rough=0.25),
    "glass_clear":     dict(hex="#EAF0EE", alpha=0.18, rough=0.03),
    "glass_amber":     dict(hex="#F0DDBF", alpha=0.55, rough=0.15),
    "appliance_champ": dict(hex="#D7C9B2", metal=0.6, rough=0.32),
    "appliance_glass": dict(hex="#2E2722", metal=0.0, rough=0.06),
    "hob_glass":       dict(hex="#3A322B", rough=0.08),
    "cast_iron":       dict(hex="#2B2622", metal=0.6, rough=0.55),
    "sink_bronze":     dict(hex="#8C7050", metal=1.0, rough=0.30),
    "leather_cognac":  dict(hex="#7A5C44", rough=0.55),
    "oak_board":       dict(hex="#A88560", rough=0.6),
    "walnut":          dict(hex="#5E4331", rough=0.45),
    "velvet_seat":     dict(hex="#D9CBB4", rough=0.85),
    "velvet_sand":     dict(hex="#BFA587", rough=0.85),
    "velvet_cream":    dict(hex="#E6DCCB", rough=0.85),
    "ceramic_cream":   dict(hex="#F1E9DC", rough=0.35),
    "ceramic_taupe":   dict(hex="#A69078", rough=0.45),
    "leaf_green":      dict(hex="#6B7B52", rough=0.7),
    "olive_green":     dict(hex="#7F8A64", rough=0.7),
    "lemon":           dict(hex="#E2BF4A", rough=0.5),
    "canvas_horizon":  dict(tex=str(TEX["painting"]), rough=0.9),
    "canvas_art":      dict(tex=str(TEX["art"]), rough=0.9),
    "light_warm":      dict(hex="#FFE7C4", emissive="#FFD9A0", rough=0.5),
    "light_glow":      dict(hex="#FFE2B5", emissive="#FFC98A", rough=0.5),
    "light_diffuser":  dict(hex="#FFF3E2", emissive="#FFE6C2", rough=0.4),
}

E: list[El] = []
MODULES = []      # cabinet schedule rows
LIGHTS = []       # lighting plan rows


def surf_parts(name, mat, cat, axis, at, facing, poly, uv, **kw):
    """surf() for a polygon that may be split in several pieces (named _a, _b ...)."""
    parts = list(poly.geoms) if poly.geom_type == "MultiPolygon" else [poly]
    parts.sort(key=lambda p: p.bounds[0])
    if len(parts) == 1:
        return [surf(name, mat, cat, axis, at, facing, parts[0], uv, **kw)]
    return [surf(f"{name}_{chr(97 + i)}", mat, cat, axis, at, facing, p, uv, **kw) for i, p in enumerate(parts)]


def add(*els):
    for e in els:
        if isinstance(e, list):
            E.extend(e)
        else:
            E.append(e)


# ------------------------------------------------------------------------------------------------
# cabinet runs
# ------------------------------------------------------------------------------------------------
SPLITS = {
    "drawers3": [PLINTH, 0.33, 0.60, CARC],
    "drawers2": [PLINTH, 0.51, CARC],
    "door": [PLINTH, CARC], "spice": [PLINTH, CARC], "bin": [PLINTH, CARC], "dw": [PLINTH, CARC],
    "oven": [PLINTH, 0.27, CARC], "fridge_drawers": [PLINTH, 0.485, 0.82],
    "lemans": [PLINTH, CARC], "tray": [PLINTH, CARC], "mwdrawer": [PLINTH, 0.47, CARC],
}
CONTENTS = {
    "drawers3": "cutlery / utensils, pans, lids", "drawers2": "deep drawers: plates, bowls", "door": "shelves",
    "spice": "300 pull-out: oils, spices", "bin": "pull-out bins: 3 sorting bins", "dw": "integrated dishwasher 60",
    "oven": "built-under oven 60 (A1-keyed) + bottom drawer", "fridge_drawers": "2 integrated fridge drawers (triangle)",
    "lemans": "LeMans corner pull-out", "blind": "blind corner (closed)", "sink": "sink base: 2 doors, waste-free plumbing",
    "open": "open niche: cookbooks, baskets", "hob": "",
    "tray": "300 pull-out: trays, chopping boards", "mwdrawer": "microwave drawer 60 (top, 0.47-0.87) + pan drawer",
}


def rect_on(axis, plane, sgn, a0, a1, t0, t1, z0, z1, name, mat, cat, **kw):
    """Box measured from a wall: axis 'w' -> wall plane w=plane, run along d; axis 'd' -> wall plane d=plane, run along w."""
    if axis == "w":
        return box(name, mat, cat, a0, a1, plane + sgn * t0, plane + sgn * t1, z0, z1, **kw)
    return box(name, mat, cat, plane + sgn * t0, plane + sgn * t1, a0, a1, z0, z1, **kw)


def base_run(prefix, axis, plane, sgn, modules, cat="base", depth=DEPTH, carc_top=CARC, front_mat="taupe_matt",
             wall_label=""):
    """modules: (num, a0, a1, kind). kinds: see SPLITS + blind, sink, open, filler."""
    for num, a0, a1, kind in modules:
        n = f"{prefix}_{num}" if kind != "filler" else f"{prefix}_filler_{num}"
        if kind == "filler":
            add(rect_on(axis, plane, sgn, a0, a1, 0.0, depth, PLINTH, carc_top, n, front_mat, cat))
            add(rect_on(axis, plane, sgn, a0, a1, 0.0, depth - 0.06, 0.0, PLINTH, n + "_plinth", "taupe_plinth", "plinth", plan=False))
            continue
        if kind == "open":
            # a real open box: back, two sides, bottom, top (no front, so nothing swings)
            T = 0.018
            add(rect_on(axis, plane, sgn, a0, a1, 0.0, T, PLINTH, carc_top, n, "taupe_matt", cat, tags=(kind,)))
            add(rect_on(axis, plane, sgn, a0, a0 + T, 0.0, depth, PLINTH, carc_top, n + "_side_a", "taupe_matt", cat))
            add(rect_on(axis, plane, sgn, a1 - T, a1, 0.0, depth, PLINTH, carc_top, n + "_side_b", "taupe_matt", cat))
            add(rect_on(axis, plane, sgn, a0 + T, a1 - T, T, depth, PLINTH, PLINTH + T, n + "_bottom", "taupe_matt", cat, plan=False))
            add(rect_on(axis, plane, sgn, a0 + T, a1 - T, T, depth, carc_top - T, carc_top, n + "_top", "taupe_matt", cat, plan=False))
        else:
            add(rect_on(axis, plane, sgn, a0, a1, 0.0, depth - 0.02, PLINTH, carc_top, n, "taupe_matt", cat, tags=(kind,)))
        add(rect_on(axis, plane, sgn, a0, a1, 0.0, depth - 0.06, 0.0, PLINTH, n + "_plinth", "taupe_plinth", "plinth", plan=False))
        MODULES.append(dict(id=n, wall=wall_label, kind=kind, width=round(a1 - a0, 3), height=round(carc_top, 3),
                            depth=round(depth, 3), a0=round(a0, 3), a1=round(a1, 3),
                            front=("none" if kind in ("blind", "open") else front_mat),
                            contents=CONTENTS.get(kind, kind)))
        if kind in ("blind",):
            continue
        if kind == "open":
            # open niche: carcass already there; add a shelf and a darker back
            add(rect_on(axis, plane, sgn, a0 + 0.018, a1 - 0.018, 0.018, depth - 0.02, 0.50, 0.518, n + "_shelf", "taupe_matt", cat, plan=False))
            continue
        fa0, fa1 = a0 + GAP / 2, a1 - GAP / 2
        if kind == "sink":
            am = (a0 + a1) / 2
            for k, (b0, b1) in enumerate(((fa0, am - GAP / 2), (am + GAP / 2, fa1))):
                add(rect_on(axis, plane, sgn, b0, b1, depth - 0.02, depth, PLINTH + GAP / 2, carc_top - GAP / 2,
                            f"{n}_front{k + 1}", front_mat, cat, plan=False))
                add(rect_on(axis, plane, sgn, b0 + 0.04, b1 - 0.04, depth, depth + 0.008, carc_top - 0.035, carc_top - 0.022,
                            f"{n}_pull{k + 1}", "bronze_brushed", cat, plan=False))
            continue
        sp = SPLITS[kind]
        for i in range(len(sp) - 1):
            z0, z1 = sp[i] + GAP / 2, sp[i + 1] - GAP / 2
            mat, fn = front_mat, f"{n}_front{i + 1}"
            if kind == "oven" and i == 1:
                mat, fn = "appliance_glass", f"{n}_oven_door"
            if kind == "mwdrawer" and i == 1:
                mat, fn = "appliance_glass", f"{n}_front{i + 1}"
            add(rect_on(axis, plane, sgn, fa0, fa1, depth - 0.02, depth, z0, z1, fn, mat, cat, plan=False))
            if kind == "oven" and i == 1:
                add(rect_on(axis, plane, sgn, fa0 + 0.05, fa1 - 0.05, depth, depth + 0.03, z1 - 0.06, z1 - 0.045,
                            f"{n}_oven_handle", "bronze_brushed", cat, plan=False))
            else:
                add(rect_on(axis, plane, sgn, fa0 + 0.04, fa1 - 0.04, depth, depth + 0.008, z1 - 0.035, z1 - 0.022,
                            f"{n}_pull{i + 1}", "bronze_brushed", cat, plan=False))


def toe_light(name, axis, plane, sgn, a0, a1, depth=DEPTH):
    add(rect_on(axis, plane, sgn, a0, a1, depth - 0.065, depth - 0.06, 0.004, 0.012, name, "light_glow", "light", plan=False))


# ---- window wall run (fronts face +w) ----------------------------------------------------------
H0, H1 = GAS_D - 0.45, GAS_D + 0.45      # 900 hob/oven module on the gas axis
WIN = [
    ("01", 0.00, 0.60, "blind"),
    ("02", 0.60, 1.05, "lemans"),
    ("03", 1.05, H0, "door"),        # 300 door hinged on the hob side: clears the open dishwasher door
    ("04", H0, H1, "oven"),
    ("05", H1, H1 + 0.45, "drawers3"),
    ("1", H1 + 0.45, 2.71, "filler"),
    ("06", 2.71, 3.21, "drawers2"),
    ("07", 3.21, 3.71, "drawers2"),
    ("08", 3.71, 4.21, "drawers2"),
    ("09", 4.21, 5.11, "drawers3"),
    ("2", 5.11, 5.125, "filler"),
    ("10", 5.125, 5.725, "drawers3"),
    ("11", 5.725, 6.325, "door"),
    ("12", 6.325, 6.625, "open"),     # no front: keeps the corner clear for the larder's left leaf
    ("3", 6.625, 6.66, "filler"),
    ("13", 6.66, 7.26, "blind"),
]
base_run("base_window_wall", "w", 0.0, +1, WIN, wall_label="window wall")
toe_light("light_toe_window_wall", "w", 0.0, +1, 0.62, 6.66)

# ---- hall wall run (fronts face +d) ------------------------------------------------------------
HALL = [
    ("1", 0.62, 0.65, "filler"),
    ("01", 0.65, 1.10, "open"),
    ("02", 1.10, 1.70, "dw"),
    ("03", SINK_W - 0.45, SINK_W + 0.45, "sink"),
    ("04", 2.60, TH["w0"], "bin"),
]
base_run("base_hall_wall", "d", 0.0, +1, HALL, wall_label="hall wall")
toe_light("light_toe_hall_wall", "d", 0.0, +1, 0.65, TH["w0"])

# ---- end wall: counter (fronts face -d) --------------------------------------------------------
END = [
    ("01", TU["w1"], TU["w1"] + 0.60, "mwdrawer"),
    ("02", TU["w1"] + 0.60, 2.37, "tray"),
]
base_run("base_end_wall", "d", 7.26, -1, END, wall_label="end wall")
toe_light("light_toe_end_wall", "d", 7.26, -1, TU["w1"], 2.37)

# ---- worktops (40 mm stone, textured top surface) ----------------------------------------------
SINK_BOWL = dict(d0=0.09, d1=0.51, w0=SINK_W - 0.37, w1=SINK_W + 0.37, z_bottom=0.70)


def worktop(name, poly):
    add(prism(name, "stone_edge", "worktop", poly, TOP - TT, TOP))
    b = poly.bounds
    add(surf(name + "_surface", "stone_top", "worktop", "z", TOP + 0.0006, +1, poly,
             dict(a0=b[0], b0=b[1], su=3.24, sv=1.20)))


worktop("worktop_window_wall", sbox(0.0, 0.0, 7.26, WT_DEPTH))
hall_wt = sbox(0.0, WT_DEPTH, WT_DEPTH, TH["w0"]).difference(
    sbox(SINK_BOWL["d0"], SINK_BOWL["w0"], SINK_BOWL["d1"], SINK_BOWL["w1"]).buffer(0.01, join_style=1))
worktop("worktop_hall_wall", hall_wt)
worktop("worktop_end_wall", sbox(7.26 - WT_DEPTH, TU["w1"], 7.26, 2.37))
# stone upstands under both windows (the sills are at 1.00, the worktop at 0.91)
for nm, (a0, a1) in (("big", (2.71, 4.21)), ("slot", (5.725, 6.925))):
    add(box(f"worktop_upstand_{nm}_window", "stone_edge", "worktop", a0, a1, 0.0, 0.02, TOP, 0.99, plan=False))

# ---- sink, tap ---------------------------------------------------------------------------------
sb = SINK_BOWL
add(box("sink_undermount", "sink_bronze", "sink", sb["d0"], sb["d1"], sb["w0"], sb["w1"], sb["z_bottom"], sb["z_bottom"] + 0.006))
for nm, (d0, d1, w0, w1) in {"n": (sb["d0"], sb["d1"], sb["w0"] - 0.008, sb["w0"]), "s": (sb["d0"], sb["d1"], sb["w1"], sb["w1"] + 0.008),
                             "hall": (sb["d0"] - 0.008, sb["d0"], sb["w0"], sb["w1"]), "front": (sb["d1"], sb["d1"] + 0.008, sb["w0"], sb["w1"])}.items():
    add(box(f"sink_wall_{nm}", "sink_bronze", "sink", d0, d1, w0, w1, sb["z_bottom"], TOP - TT, plan=False))
add(cyl("sink_waste", "bronze_dark", "sink", 0.30, SINK_W, 0.045, sb["z_bottom"] + 0.006, sb["z_bottom"] + 0.009, plan=False))
# bronze bridge tap behind the bowl, on the sink axis
add(cyl("tap_base", "bronze_brushed", "tap", 0.045, SINK_W, 0.028, TOP, TOP + 0.03, plan=False))
add(cyl("tap_column", "bronze_brushed", "tap", 0.045, SINK_W, 0.014, TOP + 0.03, TOP + 0.36, plan=False))
add(box("tap_spout", "bronze_brushed", "tap", 0.045, 0.27, SINK_W - 0.011, SINK_W + 0.011, TOP + 0.33, TOP + 0.355, plan=False))
add(cyl("tap_outlet", "bronze_brushed", "tap", 0.27, SINK_W, 0.013, TOP + 0.28, TOP + 0.345, plan=False))
add(cyl("tap_lever", "bronze_brushed", "tap", 0.045, SINK_W + 0.06, 0.008, TOP + 0.03, TOP + 0.13, plan=False))

# ---- gas hob 75 on the gas axis ----------------------------------------------------------------
HOB = dict(d0=GAS_D - 0.375, d1=GAS_D + 0.375, w0=0.06, w1=0.57)
add(box("hob_gas_75", "hob_glass", "hob", HOB["d0"], HOB["d1"], HOB["w0"], HOB["w1"], TOP, TOP + 0.006))
burners = [(-0.24, 0.17, 0.035), (-0.24, 0.45, 0.045), (0.24, 0.17, 0.045), (0.24, 0.45, 0.035), (0.0, 0.315, 0.065)]
for i, (dd, ww, r) in enumerate(burners, 1):
    add(cyl(f"hob_burner_{i}", "bronze_brushed", "hob", GAS_D + dd, ww, r, TOP + 0.006, TOP + 0.03, plan=False))
for i, (d0, d1) in enumerate(((HOB["d0"] + 0.02, GAS_D - 0.005), (GAS_D + 0.005, HOB["d1"] - 0.02)), 1):
    for k, ww in enumerate((0.09, 0.315, 0.54)):
        add(box(f"hob_grate_{i}_{k + 1}", "cast_iron", "hob", d0, d1, ww - 0.006, ww + 0.006, TOP + 0.03, TOP + 0.042, plan=False))
    for k, dd in enumerate(np.linspace(d0, d1, 4)):
        add(box(f"hob_grate_{i}_x{k + 1}", "cast_iron", "hob", dd - 0.006, dd + 0.006, 0.09, 0.54, TOP + 0.03, TOP + 0.042, plan=False))
for i, dd in enumerate(np.linspace(HOB["d0"] + 0.10, HOB["d1"] - 0.10, 5), 1):
    add(cyl(f"hob_knob_{i}", "bronze_brushed", "hob", dd, 0.605, 0.018, 0.80, 0.83, plan=False))

# ---- hood: cream plaster mantel to the big window's head, bronze base band, duct to the hole --
HOOD = dict(d0=GAS_D - 0.50, d1=GAS_D + 0.50, z0=1.61, top=2.70)
mpts = [(0.0, HOOD["z0"] + 0.03), (0.53, HOOD["z0"] + 0.03), (0.53, 1.72)]
for k in range(1, 17):            # a soft convex sweep from the band up to the chimney breast
    t = k / 16
    mpts.append((0.53 - 0.17 * (1 - (1 - t) ** 2), 1.72 + 0.46 * t))
mpts += [(0.36, HOOD["top"]), (0.0, HOOD["top"])]
mantel = Polygon(mpts)
add(El("hood_mantel", "vprism_d", "cream_plaster", "hood", dict(poly=mantel, d0=HOOD["d0"], d1=HOOD["d1"])))
add(box("hood_band", "bronze_brushed", "hood", HOOD["d0"] - 0.005, HOOD["d1"] + 0.005, 0.0, 0.535, HOOD["z0"], HOOD["z0"] + 0.03))
add(box("light_hood_task", "light_diffuser", "light", HOOD["d0"] + 0.12, HOOD["d1"] - 0.12, 0.10, 0.46, HOOD["z0"] - 0.002, HOOD["z0"], plan=False))
add(cyl("hood_duct_rise", "bronze_dark", "hood", GAS_D, 0.20, 0.0625, 1.70, 2.4375, plan=False))
add(box("hood_duct_to_hole", "bronze_dark", "hood", GAS_D - 0.0625, GAS_D + 0.0625, 0.0, 0.2625, 2.4375, 2.5625, plan=False))


# ---- decorative tiers each side of the hood (owner's video): three floating stone shelves a side --
def vase(d, w, z0, h, r, style="amphora"):
    """A turned vessel: profile (radius, height) revolved about the vertical axis."""
    prof = {
        "amphora": [(0, 0), (0.55, 0), (0.85, 0.12), (1.0, 0.38), (0.88, 0.66), (0.45, 0.86), (0.40, 0.94), (0.48, 1.0)],
        "bud":     [(0, 0), (0.70, 0), (1.0, 0.18), (0.95, 0.45), (0.45, 0.70), (0.28, 0.80), (0.30, 0.96), (0.38, 1.0)],
        "bowl":    [(0, 0), (0.55, 0), (0.80, 0.25), (0.97, 0.70), (1.0, 1.0), (0.93, 1.0), (0.86, 0.55), (0.55, 0.30)],
        "jar":     [(0, 0), (0.85, 0), (1.0, 0.15), (1.0, 0.80), (0.75, 0.92), (0.70, 1.0)],
    }[style]
    pts = [(r * a, h * b) for a, b in prof]
    pts.append((0.0, h * prof[-1][1]))          # close on the axis (the bowl's inner floor, the others' mouth)
    m = trimesh.creation.revolve(np.array(pts), sections=48)
    m.apply_translation([d, w, z0])
    return m


SH_DECOR = {   # (shelf index, d offset from the shelf's hood-far end, style, h, r, material) - right side mirrored
    "left": [(0, 0.10, "amphora", 0.24, 0.065, "ceramic_cream"), (0, 0.26, "bud", 0.15, 0.040, "ceramic_taupe"),
             (1, 0.09, "bud", 0.22, 0.045, "glass_amber"), (1, 0.24, "bowl", 0.06, 0.075, "ceramic_cream"),
             (2, 0.17, "bowl", 0.065, 0.085, "ceramic_taupe")],
    "right": [(0, 0.11, "jar", 0.20, 0.060, "ceramic_taupe"), (0, 0.26, "bud", 0.13, 0.035, "glass_amber"),
              (1, 0.12, "amphora", 0.21, 0.055, "ceramic_cream"), (1, 0.27, "bowl", 0.05, 0.05, "ceramic_taupe"),
              (2, 0.18, "jar", 0.07, 0.07, "ceramic_cream")],
}
for side in ("left", "right"):
    s0, s1 = SHELF[side]
    for k, ztop in enumerate(SHELF["tops"], 1):
        add(box(f"shelf_hood_{side}_{k}", "stone_edge", "shelf", s0, s1, 0.0, SHELF["depth"], ztop - SHELF["t"], ztop))
        add(box(f"light_shelf_hood_{side}_{k}", "light_glow", "light", s0 + 0.02, s1 - 0.02, SHELF["depth"] - 0.05,
                SHELF["depth"] - 0.035, ztop - SHELF["t"] - 0.004, ztop - SHELF["t"], plan=False))
    for j, (k, off, style, hh, rr, mat) in enumerate(SH_DECOR[side], 1):
        dd = s0 + off if side == "left" else s1 - off
        add(mesh_el(f"decor_shelf_{side}_{j}", mat, "decor", vase(dd, 0.12, SHELF["tops"][k], hh, rr, style), plan=False))

# ---- tile 1 splashback: one 60 cm course laid horizontally; behind the hob a vertical book-matched pair --
# (the pair runs 0.91-2.11 with its only joint on the gas axis, so no thin strip shows under the hood band at 1.61)
T1 = dict(z0=TOP, z1=WC_Z[0])
ww = unary_union([sbox(0.0, T1["z0"], HOOD["d0"], T1["z1"]), sbox(HOOD["d1"], T1["z0"], 2.71, T1["z1"]),
                  sbox(4.21, T1["z0"], 5.725, T1["z1"]), sbox(6.925, T1["z0"], 7.26, T1["z1"])])
add(surf_parts("tile1_splash_window_wall", "tile1_marble", "splash", "w", 0.004, +1, ww,
         dict(a0=0, b0=TOP, su=2.40, sv=1.20, mirror=GAS_D)))
add(surf("tile1_splash_window_wall_hob", "tile1_marble", "splash", "w", 0.004, +1,
         sbox(HOOD["d0"], T1["z0"], HOOD["d1"], T1["z0"] + 1.20),
         dict(a0=0, b0=TOP, su=2.40, sv=1.20, mirror=GAS_D, swap=True)))
add(surf("tile1_splash_hall_wall", "tile1_marble", "splash", "d", 0.004, +1, sbox(0.0, T1["z0"], TH["w0"], T1["z1"]),
         dict(a0=0, b0=TOP, su=2.40, sv=1.20, mirror=SINK_W)))
add(surf_parts("tile1_splash_end_wall", "tile1_marble", "splash", "d", 7.256, -1,
         unary_union([sbox(0.0, T1["z0"], 0.62, T1["z1"]), sbox(TU["w1"], T1["z0"], 2.37, T1["z1"])]),
         dict(a0=1.17, b0=TOP, su=2.40, sv=1.20)))   # joints at w -0.03 / 1.17 / 2.37: one piece each side, no sliver
# slot window reveals in Tile 1 + a bronze frame on the wall face
SW = ksite.WINDOW_SLOT
for nm, at, fac in (("jamb_a", SW["d0"], +1), ("jamb_b", SW["d1"], -1)):
    add(surf(f"tile1_slot_reveal_{nm}", "tile1_marble", "splash", "d", at + fac * 0.002, fac,
             sbox(-0.105, SW["sill"], 0.0, SW["head"]), dict(a0=-0.105, b0=SW["sill"], su=2.40, sv=1.20)))
add(surf("tile1_slot_reveal_sill", "tile1_marble", "splash", "z", SW["sill"] + 0.002, +1,
         sbox(SW["d0"], -0.105, SW["d1"], 0.0), dict(a0=SW["d0"], b0=-0.105, su=2.40, sv=1.20)))
fr = 0.012
add(box("trim_slot_window_top", "bronze_brushed", "trim", SW["d0"] - fr, SW["d1"] + fr, 0.0, 0.006, SW["head"], SW["head"] + fr, plan=False))
add(box("trim_slot_window_a", "bronze_brushed", "trim", SW["d0"] - fr, SW["d0"], 0.0, 0.006, SW["sill"], SW["head"], plan=False))
add(box("trim_slot_window_b", "bronze_brushed", "trim", SW["d1"], SW["d1"] + fr, 0.0, 0.006, SW["sill"], SW["head"], plan=False))

# ---- wall cupboards over the slot window (cream gloss), glass display cabinets at both ends -----
WC = [("01", 5.125, 5.725, "glass"), ("02", 5.725, 6.325, "solid"), ("03", 6.325, 6.925, "solid"), ("04", 6.925, 7.225, "glass")]
z0, z1 = WC_Z
for num, a0, a1, kind in WC:
    n = f"wallcab_window_wall_{num}"
    MODULES.append(dict(id=n, wall="window wall (over slot window)", kind="wall " + kind, width=round(a1 - a0, 3),
                        height=round(z1 - z0, 3), depth=WC_DEPTH, a0=a0, a1=a1, front="cream_gloss" + (" + glass" if kind == "glass" else ""),
                        contents="lit display: glasses, ceramics" if kind == "glass" else "plates, mugs (Blum Aventos lift-up)"))
    if kind == "solid":
        add(box(n, "cream_gloss", "wallcab", a0, a1, 0.0, WC_DEPTH - 0.02, z0, z1))
        add(box(n + "_front", "cream_gloss", "wallcab", a0 + GAP / 2, a1 - GAP / 2, WC_DEPTH - 0.02, WC_DEPTH, z0 + GAP / 2, z1 - GAP / 2, plan=False))
        add(box(n + "_pull", "bronze_brushed", "wallcab", a0 + 0.06, a1 - 0.06, WC_DEPTH, WC_DEPTH + 0.008, z0 + 0.02, z0 + 0.033, plan=False))
        continue
    t = 0.018
    add(box(n, "cream_gloss", "wallcab", a0, a1, 0.0, 0.012, z0, z1))                      # back
    add(box(n + "_side_a", "cream_gloss", "wallcab", a0, a0 + t, 0.0, WC_DEPTH, z0, z1, plan=False))
    add(box(n + "_side_b", "cream_gloss", "wallcab", a1 - t, a1, 0.0, WC_DEPTH, z0, z1, plan=False))
    add(box(n + "_bottom", "cream_gloss", "wallcab", a0, a1, 0.0, WC_DEPTH, z0, z0 + t, plan=False))
    add(box(n + "_top", "cream_gloss", "wallcab", a0, a1, 0.0, WC_DEPTH, z1 - t, z1, plan=False))
    for k, zs in enumerate((1.79, 2.07), 1):
        add(box(f"{n}_shelf{k}", "glass_clear", "wallcab", a0 + t, a1 - t, 0.012, WC_DEPTH - 0.03, zs, zs + 0.008, plan=False))
    # bronze-framed glass door
    add(box(n + "_door_glass", "glass_clear", "wallcab", a0 + 0.02, a1 - 0.02, WC_DEPTH - 0.012, WC_DEPTH - 0.006, z0 + 0.02, z1 - 0.02, plan=False))
    for side, (b0, b1, c0, c1) in {"l": (a0 + GAP, a0 + 0.022, z0, z1), "r": (a1 - 0.022, a1 - GAP, z0, z1),
                                   "b": (a0, a1, z0 + GAP, z0 + 0.022), "t": (a0, a1, z1 - 0.022, z1 - GAP)}.items():
        add(box(f"{n}_door_frame_{side}", "bronze_brushed", "wallcab", b0, b1, WC_DEPTH - 0.02, WC_DEPTH, c0, c1, plan=False))
    add(box(f"light_{n}_inside", "light_warm", "light", a0 + t, a1 - t, 0.02, 0.04, z1 - t - 0.012, z1 - t, plan=False))
    # display: ceramics and glasses
    for k, zs in enumerate((z0 + t, 1.79 + 0.008, 2.07 + 0.008)):
        n_obj = 2 if (a1 - a0) > 0.45 else 1
        for j in range(n_obj):
            dc = a0 + (a1 - a0) * (j + 1) / (n_obj + 1)
            hgt = (0.16, 0.20, 0.13)[(k + j) % 3]
            mat = ("ceramic_cream", "ceramic_taupe", "glass_amber")[(k + 2 * j) % 3]
            add(cyl(f"decor_{n}_vessel_{k}{j}", mat, "decor", dc, 0.17, 0.045 + 0.01 * ((k + j) % 2), zs, zs + hgt, plan=False))
add(box("wallcab_window_wall_filler_1", "cream_gloss", "wallcab", 7.225, 7.26, 0.0, WC_DEPTH, z0, z1))
add(box("light_under_wallcab", "light_diffuser", "light", 5.14, 7.21, 0.24, 0.27, z0 - 0.004, z0, plan=False))
add(box("light_up_wallcab", "light_glow", "light", 5.14, 7.21, 0.15, 0.20, z1, z1 + 0.004, plan=False))

# ---- tall unit, far end left (not in w 0-0.60): a double-door larder that opens right and left --
# two pairs of leaves split on the wall-cupboard line 1.51; a 50 mm filler at the corner lets the left leaf open past
# the window run's worktop edge
n = "tall_end_wall_01"
TUM = (TU["w0"] + TU["w1"]) / 2
add(box(n, "taupe_matt", "tall", TU["d0"] + 0.02, TU["d1"], TU["w0"], TU["w1"], PLINTH, TALL))
add(box(n + "_plinth", "taupe_plinth", "plinth", TU["d0"] + 0.06, TU["d1"], TU["w0"], TU["w1"], 0.0, PLINTH, plan=False))
add(box("tall_end_wall_filler_1", "taupe_matt", "tall", TU["d0"], TU["d1"], 0.62, TU["w0"], PLINTH, TALL))
add(box("tall_end_wall_filler_1_plinth", "taupe_plinth", "plinth", TU["d0"] + 0.06, TU["d1"], 0.62, TU["w0"], 0.0, PLINTH, plan=False))
k = 0
for zz0, zz1 in ((PLINTH, WC_Z[0]), (WC_Z[0], TALL)):
    for b0, b1, pw in ((TU["w0"], TUM, TUM - 0.045), (TUM, TU["w1"], TUM + 0.032)):
        k += 1
        add(box(f"{n}_front{k}", "taupe_matt", "tall", TU["d0"], TU["d0"] + 0.02, b0 + GAP / 2, b1 - GAP / 2, zz0 + GAP / 2, zz1 - GAP / 2, plan=False))
        pz = (0.95, 1.40) if zz0 < 1.0 else (zz0 + 0.05, zz0 + 0.35)
        add(box(f"{n}_pull{k}", "bronze_brushed", "tall", TU["d0"] - 0.008, TU["d0"], pw, pw + 0.013, pz[0], pz[1], plan=False))
add(box("light_up_tall", "light_glow", "light", TU["d0"] + 0.08, TU["d1"] - 0.05, TU["w0"] + 0.05, TU["w1"] - 0.05, TALL, TALL + 0.004, plan=False))
MODULES.append(dict(id=n, wall="end wall", kind="tall (double-door larder)", width=round(TU["w1"] - TU["w0"], 3), height=TALL,
                    depth=0.60, a0=TU["w0"], a1=TU["w1"], front="taupe_matt, 2 pairs of 400 leaves",
                    hinge="pairs: left leaves hinged at w 0.67, right leaves at w 1.47: opens right and left (owner's video)",
                    contents="lower pair 0.15-1.51: 3 internal pull-out drawers + shelf (dry goods, baking); "
                             "upper pair 1.51-2.35: shelves, rarely used items; 50 mm filler at the corner (w 0.62-0.67)"))

# ---- water-heater tall unit on the hall wall, beside the lantern screen (owner's video) -----------
# lower door: brooms and cleaning; upper door (shorter): the water heater. Both hinged on the door-H side, so they
# open to the left as you face them. A 40 mm filler against the screen lets them open to 90°.
n = "tall_hall_wall_01"
add(box(n, "taupe_matt", "tall", TH["d0"], TH["d1"] - 0.02, TH["w0"], TH["w1"], PLINTH, TALL))
add(box(n + "_plinth", "taupe_plinth", "plinth", TH["d0"], TH["d1"] - 0.06, TH["w0"], TH["w1"], 0.0, PLINTH, plan=False))
add(box("tall_hall_wall_filler_1", "taupe_matt", "tall", TH["d0"], TH["d1"], TH["w1"], TH["w1"] + 0.04, PLINTH, TALL))
add(box("tall_hall_wall_filler_1_plinth", "taupe_plinth", "plinth", TH["d0"], TH["d1"] - 0.06, TH["w1"], TH["w1"] + 0.04, 0.0, PLINTH, plan=False))
for k, (zz0, zz1) in enumerate(((PLINTH, WC_Z[0]), (WC_Z[0], TALL)), 1):
    add(box(f"{n}_front{k}", "taupe_matt", "tall", TH["d1"] - 0.02, TH["d1"], TH["w0"] + GAP / 2, TH["w1"] - GAP / 2,
            zz0 + GAP / 2, zz1 - GAP / 2, plan=False))
    pz = (0.95, 1.40) if k == 1 else (zz0 + 0.05, zz0 + 0.35)
    add(box(f"{n}_pull{k}", "bronze_brushed", "tall", TH["d1"], TH["d1"] + 0.008, TH["w0"] + 0.032, TH["w0"] + 0.045, pz[0], pz[1], plan=False))
add(box(f"{n}_pull_vent", "bronze_dark", "tall", TH["d1"], TH["d1"] + 0.003, TH["w0"] + 0.06, TH["w1"] - 0.06, TALL - 0.045, TALL - 0.033, plan=False))
add(box("light_up_tall_hall", "light_glow", "light", TH["d0"] + 0.05, TH["d1"] - 0.10, TH["w0"] + 0.05, TH["w1"] - 0.05, TALL, TALL + 0.004, plan=False))
MODULES.append(dict(id=n, wall="hall wall (beside door H)", kind="tall (water heater)", width=round(TH["w1"] - TH["w0"], 3),
                    height=TALL, depth=0.60, a0=TH["w0"], a1=TH["w1"], front="taupe_matt, 2 doors",
                    hinge="both doors hinged at w 3.60 (door-H side): they open to the left as you face them (owner's video)",
                    contents="lower door 0.15-1.51: brooms, mop, ironing board, cleaning; upper door 1.51-2.35: the water heater "
                             "(electric, ASSUMED ≤ 60 L, Ø ≤ 0.50 x ≤ 0.78 h), ventilated top slot; the wall's pipe chase runs in a 50 mm "
                             "service void behind the back panel; 40 mm filler at the screen (w 3.60-3.64)"))

# ---- fridge housing: taupe panels on the floor, cream bridge, top 2.35 --------------------------
FH_PANELS = [(2.37, 2.39), (3.15, 3.17), (4.00, 4.02)]
for i, (w0, w1) in enumerate(FH_PANELS, 1):
    add(box(f"tall_end_wall_fridge_panel_{i}", "taupe_matt", "tall", HOUSING_FRONT, 7.26, w0, w1, 0.0, TALL))
for i, (w0, w1, z_low) in enumerate(((2.39, 3.15, F1["h"] + 0.10), (3.17, 4.00, F2["h"] + 0.10)), 1):
    add(box(f"tall_end_wall_fridge_bridge_{i}", "cream_gloss", "tall", HOUSING_FRONT + 0.02, 7.26, w0, w1, z_low, TALL))
    add(box(f"tall_end_wall_fridge_bridge_{i}_front", "cream_gloss", "tall", HOUSING_FRONT, HOUSING_FRONT + 0.02, w0 + GAP, w1 - GAP,
            z_low + GAP, TALL - GAP, plan=False))
    add(box(f"tall_end_wall_fridge_bridge_{i}_pull", "bronze_brushed", "tall", HOUSING_FRONT - 0.008, HOUSING_FRONT, w0 + 0.06, w1 - 0.06,
            z_low + 0.02, z_low + 0.033, plan=False))
add(box("light_up_fridge", "light_glow", "light", HOUSING_FRONT + 0.06, 7.20, 2.42, 3.97, TALL, TALL + 0.004, plan=False))
MODULES.append(dict(id="tall_end_wall_fridge_housing", wall="end wall", kind="fridge housing", width=1.65, height=TALL,
                    depth=round(7.26 - HOUSING_FRONT, 3), a0=2.37, a1=4.02, front="taupe panels + cream_gloss bridge",
                    contents="F1 + F2 free-standing; bridge 1.95-2.35 with lift-up fronts (trays, rarely used)"))


def fridge(tag, F):
    d0, d1, w0, w1, h, t = F["d0"], F["d1"], F["w0"], F["w1"], F["h"], F["door_t"]
    add(box(f"fridge_{tag}_body", "appliance_champ", "appliance", d0 + t, d1, w0, w1, 0.02, h))
    split = h - F["freezer"]
    add(box(f"fridge_{tag}_door_freezer", "appliance_champ", "appliance", d0, d0 + t - 0.002, w0 + 0.002, w1 - 0.002, split + 0.004, h - 0.004, plan=False))
    add(box(f"fridge_{tag}_door_fridge", "appliance_champ", "appliance", d0, d0 + t - 0.002, w0 + 0.002, w1 - 0.002, 0.05, split - 0.004, plan=False))
    # handles on the left (low w) side: doors hinged on the right (lobby side)
    for nm, (zz0, zz1) in (("freezer", (split + 0.06, split + 0.30)), ("fridge", (split - 0.55, split - 0.08))):
        add(box(f"fridge_{tag}_handle_{nm}", "bronze_brushed", "appliance", d0 - 0.035, d0, w0 + 0.035, w0 + 0.05, zz0, zz1, plan=False))


fridge("F1", F1)
fridge("F2", F2)

# ---- the island: one warm stone slab floating on a fluted taupe body ---------------------------
add(prism("island_top", "stone_edge", "island", ISLAND_TOP, *ISLAND_SLAB))
b = ISLAND_TOP.bounds
add(surf("island_top_surface", "stone_top", "island", "z", ISLAND_SLAB[1] + 0.0006, +1, ISLAND_TOP,
         dict(a0=b[0], b0=b[1], su=3.24, sv=1.20)))
IB = dict(d0=1.93, d1=4.99, w0=1.88, w1=2.64)          # carcass
add(box("island_body", "taupe_matt", "island", IB["d0"], IB["d1"], IB["w0"], IB["w1"], PLINTH, 0.82))
add(box("island_spacer", "bronze_dark", "island", IB["d0"] + 0.06, IB["d1"] - 0.06, IB["w0"] + 0.06, IB["w1"] - 0.06, 0.82, ISLAND_SLAB[0], plan=False))
add(box("light_island_slab", "light_glow", "light", IB["d0"] + 0.07, IB["d1"] - 0.07, IB["w0"] + 0.07, IB["w1"] - 0.07, 0.832, 0.838, plan=False))
add(box("island_plinth", "taupe_plinth", "plinth", IB["d0"] + 0.06, IB["d1"] - 0.06, IB["w0"] + 0.04, IB["w1"] - 0.04, 0.0, PLINTH, plan=False))
add(box("light_toe_island", "light_glow", "light", IB["d0"] + 0.055, IB["d1"] - 0.055, IB["w0"] + 0.035, IB["w1"] - 0.035, 0.004, 0.010, plan=False))


def fluted_strip(a0, a1, base, outer, pitch=0.032, depth=0.007, flat=0.006, res=6):
    """Outline points along a from a0 to a1 at the outer face (base->outer direction), with concave flutes."""
    pts = []
    n = int((a1 - a0) // pitch)
    margin = ((a1 - a0) - n * pitch) / 2
    sgn = 1 if outer > base else -1
    pts.append((a0, outer))
    a = a0 + margin
    for _ in range(n):
        pts.append((a + flat / 2, outer))
        g0, g1 = a + flat / 2, a + pitch - flat / 2
        for k in range(1, res):
            tt = k / res
            pts.append((g0 + (g1 - g0) * tt, outer - sgn * depth * math.sin(math.pi * tt)))
        pts.append((g1, outer))
        a += pitch
    pts.append((a1, outer))
    return pts


# south face (stool side): fluted cladding w 2.64 -> 2.672
south = [(IB["d0"], IB["w1"])] + fluted_strip(IB["d0"], IB["d1"], IB["w1"], IB["w1"] + 0.032) + [(IB["d1"], IB["w1"])]
add(prism("island_flutes_south", "taupe_matt", "island", Polygon(south).buffer(0), PLINTH, 0.82))
# ends: fluted cladding across w, 30 mm proud
for nm, d_in, d_out in (("hall_end", IB["d0"], IB["d0"] - 0.032), ("far_end", IB["d1"], IB["d1"] + 0.032)):
    pts = fluted_strip(IB["w0"] - 0.02, IB["w1"] + 0.032, d_in, d_out)
    poly = Polygon([(d_in, IB["w0"] - 0.02)] + [(dd, ww) for (ww, dd) in pts] + [(d_in, IB["w1"] + 0.032)]).buffer(0)
    add(prism(f"island_flutes_{nm}", "taupe_matt", "island", poly, PLINTH, 0.82))
# north face (cooking side): fridge drawers carry the triangle, pan drawers beside them
ISL = [("1", 1.93, 1.96, "filler"), ("01", 1.96, 2.56, "fridge_drawers"), ("02", 2.56, 3.46, "drawers3"),
       ("03", 3.46, 4.36, "drawers3"), ("04", 4.36, 4.96, "drawers3"), ("2", 4.96, 4.99, "filler")]
for num, a0, a1, kind in ISL:
    nm = f"island_north_{num}" if kind != "filler" else f"island_north_filler_{num}"
    if kind == "filler":
        add(box(nm, "taupe_matt", "island", a0, a1, IB["w0"] - 0.02, IB["w0"], PLINTH, 0.82, plan=False))
        continue
    sp = [PLINTH, 0.485, 0.82] if kind == "fridge_drawers" else [PLINTH, 0.37, 0.59, 0.82]
    for i in range(len(sp) - 1):
        add(box(f"{nm}_front{i + 1}", "taupe_matt", "island", a0 + GAP / 2, a1 - GAP / 2, IB["w0"] - 0.02, IB["w0"],
                sp[i] + GAP / 2, sp[i + 1] - GAP / 2, plan=False))
        add(box(f"{nm}_pull{i + 1}", "bronze_brushed", "island", a0 + 0.04, a1 - 0.04, IB["w0"] - 0.028, IB["w0"] - 0.02,
                sp[i + 1] - 0.035, sp[i + 1] - 0.022, plan=False))
    MODULES.append(dict(id=nm, wall="island (cooking side)", kind=kind, width=round(a1 - a0, 3), height=0.67, depth=0.58,
                        a0=a0, a1=a1, front="taupe_matt", contents=CONTENTS[kind]))
add(box("island_fridge_drawers", "appliance_champ", "island", 1.97, 2.55, IB["w0"] + 0.005, IB["w0"] + 0.56, PLINTH + 0.01, 0.81, plan=False))
MODULES.append(dict(id="island_south_fluted", wall="island (stool side)", kind="fluted panel", width=3.06, height=0.67, depth=0.032,
                    a0=IB["d0"], a1=IB["d1"], front="taupe_matt fluted 32 mm pitch, 7 mm deep", contents="(closed: knee space under the 0.35 overhang)"))

# ---- stools (counter height, curved low back, slender bronze frame, cognac leather) ----------
def stool_parts(d, w):
    seat = trimesh.creation.cylinder(radius=0.205, height=0.035, sections=64)
    seat.apply_translation([d, w, 0.6325])
    cushion = trimesh.creation.cylinder(radius=0.192, height=0.022, sections=64)
    cushion.apply_translation([d, w, 0.661])
    # curved back band facing away from the island (+w), 150 degrees
    pts_o, pts_i = [], []
    for k in range(41):
        a = math.radians(90 - 75 + 150 * k / 40)
        pts_o.append((d + 0.205 * math.cos(a), w + 0.205 * math.sin(a)))
        pts_i.append((d + 0.183 * math.cos(a), w + 0.183 * math.sin(a)))
    band = trimesh.creation.extrude_polygon(Polygon(pts_o + pts_i[::-1]), 0.11)
    band.apply_translation([0, 0, 0.755])
    leather = trimesh.util.concatenate([seat, cushion, band])
    frame = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        top = [d + 0.15 * math.cos(a), w + 0.15 * math.sin(a), 0.615]
        bot = [d + 0.195 * math.cos(a), w + 0.195 * math.sin(a), 0.0]
        frame.append(trimesh.creation.cylinder(radius=0.0105, sections=12, segment=[bot, top]))
    for a_deg in (40, 140):
        a = math.radians(a_deg)
        frame.append(trimesh.creation.cylinder(radius=0.007, sections=10, segment=[
            [d + 0.17 * math.cos(a), w + 0.17 * math.sin(a), 0.65], [d + 0.194 * math.cos(a), w + 0.194 * math.sin(a), 0.76]]))
    ring = trimesh.creation.torus(major_radius=0.178, minor_radius=0.008, major_sections=48, minor_sections=10)
    ring.apply_translation([d, w, 0.285])
    frame.append(ring)
    return leather, trimesh.util.concatenate(frame)


for i, d in enumerate(STOOLS_D, 1):
    lea, frm = stool_parts(d, STOOL_W)
    add(mesh_el(f"stool_{i}_seat", "leather_cognac", "furniture", lea))
    add(mesh_el(f"stool_{i}_frame", "bronze_brushed", "furniture", frm, plan=False))

# ---- the lantern screen at door H --------------------------------------------------------------
SCR = dict(d0=0.0, d1=1.25, w0=TH["w1"] + 0.04, w1=4.19, r=0.275, glass_d1=0.95)   # w0 3.64: the heater unit + filler stand before it


def screen_outline(fluted=True):
    """Straight part + fluted half-round end at d 1.25."""
    r, cd, cw = SCR["r"], SCR["d1"] - SCR["r"], (SCR["w0"] + SCR["w1"]) / 2
    pts = [(SCR["d0"], SCR["w0"]), (cd, SCR["w0"])]
    n = 30
    for k in range(1, 6 * n):
        th = -math.pi / 2 + math.pi * k / (6 * n)
        rr = r - (0.006 * math.sin(math.pi * ((k % 6) / 6)) if fluted else 0.0)
        pts.append((cd + rr * math.cos(th), cw + rr * math.sin(th)))
    pts += [(cd, SCR["w1"]), (SCR["d0"], SCR["w1"])]
    return Polygon(pts).buffer(0)


fp = screen_outline()
cavity = sbox(0.04, 4.05, SCR["glass_d1"], 4.20)
niche = sbox(0.64, SCR["w0"] - 0.01, 1.04, 3.81)
NICHE_Z = (0.95, 2.25)
add(prism("screen_base", "taupe_matt", "screen", fp, 0.0, PLINTH))
add(prism("screen_core", "taupe_matt", "screen", fp.difference(cavity).difference(niche), PLINTH, TALL - 0.05))
add(prism("screen_core_low", "taupe_matt", "screen", niche, PLINTH, NICHE_Z[0], plan=False))
add(prism("screen_core_high", "taupe_matt", "screen", niche, NICHE_Z[1], TALL - 0.05, plan=False))
add(prism("screen_cap", "bronze_brushed", "screen", fp, TALL - 0.05, TALL - 0.04, plan=False))
add(prism("screen_top", "taupe_matt", "screen", fp, TALL - 0.04, TALL, plan=False))
# lit cavity: warm light panel + reeded glass face (the guests' side)
add(box("light_screen_lantern", "light_warm", "light", 0.05, SCR["glass_d1"] - 0.01, 4.05, 4.06, PLINTH + 0.02, TALL - 0.07, plan=False))
# glass face 4 mm behind the bronze frame, which stops flush with the jamb line w 4.19
reeds = [(0.04, 4.166)]
pitch = 0.018
k = 0
dd = 0.04
while dd + pitch <= SCR["glass_d1"] + 1e-9:
    for j in range(1, 6):
        tt = j / 6
        reeds.append((dd + pitch * tt, 4.186 - 0.004 * (1 - math.sin(math.pi * tt))))
    dd += pitch
reeds += [(SCR["glass_d1"], 4.186), (SCR["glass_d1"], 4.166)]
add(prism("screen_glass", "glass_reeded", "screen", Polygon(reeds).buffer(0), PLINTH + 0.01, TALL - 0.06))
for nm, (d0, d1) in (("a", (0.0, 0.04)), ("b", (SCR["glass_d1"], SCR["glass_d1"] + 0.01))):
    add(box(f"screen_glass_frame_{nm}", "bronze_brushed", "screen", d0, d1, 4.15, 4.19, PLINTH, TALL - 0.05, plan=False))
add(box("screen_glass_frame_low", "bronze_brushed", "screen", 0.0, SCR["glass_d1"] + 0.01, 4.15, 4.19, PLINTH, PLINTH + 0.012, plan=False))
add(box("screen_glass_frame_high", "bronze_brushed", "screen", 0.0, SCR["glass_d1"] + 0.01, 4.15, 4.19, TALL - 0.062, TALL - 0.05, plan=False))
# niche on the kitchen side: Tile 1 back, two stone shelves, light
NICHE_CUTS = (NICHE_Z[0], 1.39, 1.82, NICHE_Z[1])      # three pieces; the two joints sit behind the stone shelves
for k in range(3):
    add(surf(f"tile1_screen_niche_{'abc'[k]}", "tile1_marble", "splash", "w", 3.8095, -1,
             sbox(0.64, NICHE_CUTS[k], 1.04, NICHE_CUTS[k + 1]), dict(a0=0.04, b0=NICHE_CUTS[k], su=2.40, sv=1.20)))
for k, zs in enumerate((1.38, 1.81), 1):
    add(box(f"screen_niche_shelf_{k}", "stone_edge", "screen", 0.64, 1.04, SCR["w0"], 3.81, zs, zs + 0.025, plan=False))
add(box("screen_niche_sill", "stone_edge", "screen", 0.64, 1.04, SCR["w0"] - 0.005, 3.81, NICHE_Z[0], NICHE_Z[0] + 0.02, plan=False))
add(box("light_screen_niche", "light_warm", "light", 0.66, 1.02, SCR["w0"] + 0.03, SCR["w0"] + 0.10, NICHE_Z[1] - 0.006, NICHE_Z[1], plan=False))
add(box("light_up_screen", "light_glow", "light", 0.05, 0.95, SCR["w0"] + 0.06, 4.12, TALL, TALL + 0.004, plan=False))
NW = (SCR["w0"] + 3.81) / 2          # niche depth centre
for k, (dd, hh, mat) in enumerate(((0.72, 0.26, "glass_amber"), (0.80, 0.30, "glass_amber"), (0.92, 0.18, "ceramic_cream")), 1):
    add(cyl(f"decor_niche_bottle_{k}", mat, "decor", dd, NW, 0.035, NICHE_Z[0] + 0.02, NICHE_Z[0] + 0.02 + hh, plan=False))
for k, dd in enumerate((0.74, 0.86, 0.97), 1):
    add(cyl(f"decor_niche_jar_{k}", "ceramic_taupe", "decor", dd, NW, 0.04, 1.405, 1.405 + 0.12, plan=False))
add(box("decor_niche_books", "ceramic_cream", "decor", 0.70, 0.98, SCR["w0"] + 0.02, 3.79, 1.835, 2.05, plan=False))
MODULES.append(dict(id="screen_lantern", wall="door H (hall end)", kind="screen", width=1.25, height=TALL, depth=round(SCR["w1"] - SCR["w0"], 3),
                    a0=0.0, a1=1.25, front="taupe_matt + reeded glass (south) + fluted round end",
                    contents="solid core hides hob + sink; lit niche (oils, salt, coffee) on the kitchen side"))

# ---- floor, inlay, wall finish -----------------------------------------------------------------
add(surf("tile2_floor", "tile2_lyra", "floor", "z", 0.002, +1, Polygon(ksite.OUTLINE),
         dict(a0=AXIS - 2.40, b0=0.02, su=2.40, sv=1.20)))
add(box("inlay_bronze_floor", "bronze_brushed", "floor", 5.135, 5.155, 0.54, 5.55, 0.0, 0.004, plan=False))
WB, WS = ksite.WINDOW_BIG, ksite.WINDOW_SLOT
win_wall = sbox(0.0, 0.0, 7.26, ksite.CEILING).difference(sbox(WB["d0"], WB["sill"], WB["d1"], WB["head"])).difference(
    sbox(WS["d0"], WS["sill"], WS["d1"], WS["head"]))
add(surf("finish_limewash_window_wall", "limewash", "finish", "w", 0.0015, +1, win_wall, dict(a0=0, b0=0, su=1, sv=1)))
add(surf("finish_limewash_hall_wall", "limewash", "finish", "d", 0.0015, +1, sbox(0.0, 0.0, 4.19, ksite.CEILING), dict(a0=0, b0=0, su=1, sv=1)))
add(surf("finish_limewash_end_wall", "limewash", "finish", "d", 7.2585, -1, sbox(0.0, 0.0, 4.02, ksite.CEILING), dict(a0=0, b0=0, su=1, sv=1)))
add(surf("finish_limewash_lobby_wall", "limewash", "finish", "w", 4.0185, -1, sbox(5.37, 0.0, 7.26, ksite.CEILING), dict(a0=0, b0=0, su=1, sv=1)))
add(surf("finish_limewash_south_wall", "limewash", "finish", "w", 5.5485, -1, sbox(0.30, 0.0, 5.25, ksite.CEILING), dict(a0=0, b0=0, su=1, sv=1)))

# ---- herb sill, art, painting, styling -----------------------------------------------------------
add(box("plant_herb_trough", "bronze_brushed", "plant", 2.81, 4.11, -0.095, -0.01, WB["sill"], WB["sill"] + 0.09))
rng = np.random.default_rng(4)
for k, dd in enumerate(np.linspace(2.88, 4.04, 9), 1):
    add(mesh_el(f"plant_herb_{k}", "leaf_green" if k % 3 else "olive_green", "plant",
                herb_clump(dd, -0.052, WB["sill"] + 0.09, rng, n=44, spread=0.068, height=0.19), plan=False))
# ---- the small bench sofa at the owner's 1W spot (sitting-room wall, between the two doors) ------
# built-in like the owner's photo: a low cabinet (doors, two drawers, doors) on a recessed plinth, a walnut top board
# with a proud edge, one long upholstered seat cushion and loose cushions leaning on the wall
B = BENCH
add(box("bench_plinth", "taupe_plinth", "bench", B["d0"] + 0.03, B["d1"] - 0.03, B["w0"] + 0.06, B["w1"], 0.0, B["plinth"]))
add(box("bench_body", "taupe_matt", "bench", B["d0"], B["d1"], B["w0"] + 0.02, B["w1"], B["plinth"], B["carc"]))
BF = [("door", B["d0"], B["d0"] + 0.25), ("door", B["d0"] + 0.25, B["d0"] + 0.50), ("drawers", B["d0"] + 0.50, B["d1"] - 0.50),
      ("door", B["d1"] - 0.50, B["d1"] - 0.25), ("door", B["d1"] - 0.25, B["d1"])]
k = 0
for j, (kind, a0, a1) in enumerate(BF):
    splits = [B["plinth"], B["carc"]] if kind == "door" else [B["plinth"], (B["plinth"] + B["carc"]) / 2, B["carc"]]
    for zz0, zz1 in zip(splits[:-1], splits[1:]):
        k += 1
        add(box(f"bench_front{k}", "taupe_matt", "bench", a0 + GAP / 2, a1 - GAP / 2, B["w0"], B["w0"] + 0.02, zz0 + GAP / 2, zz1 - GAP / 2, plan=False))
        if kind == "door":     # vertical pulls at the meeting stiles of each pair
            pd = a1 - 0.045 if j in (0, 3) else a0 + 0.032
            add(box(f"bench_pull{k}", "bronze_brushed", "bench", pd, pd + 0.013, B["w0"] - 0.008, B["w0"], zz0 + 0.07, zz1 - 0.07, plan=False))
        else:
            add(box(f"bench_pull{k}", "bronze_brushed", "bench", a0 + 0.12, a1 - 0.12, B["w0"] - 0.008, B["w0"], zz1 - 0.040, zz1 - 0.027, plan=False))
add(box("light_toe_bench", "light_glow", "light", B["d0"] + 0.06, B["d1"] - 0.06, B["w0"] + 0.065, B["w0"] + 0.075, 0.004, 0.010, plan=False))
add(box("bench_top", "walnut", "bench", B["d0"] - 0.01, B["d1"] + 0.01, B["w0"] - 0.02, B["w1"], B["carc"], B["top"]))
cush = soft_box((B["d1"] - B["d0"] - 0.02, B["w1"] - B["w0"] - 0.005, B["seat"] - B["top"] - 0.012), 0.03, puff=0.012)
cush.apply_translation([BENCH_C, (B["w0"] + B["w1"] - 0.005) / 2, (B["top"] + B["seat"] - 0.012) / 2])
add(mesh_el("bench_cushion_seat", "velvet_seat", "bench", cush))
for j, (dc, wid, mat, yaw) in enumerate(((2.12, 0.40, "velvet_sand", -5), (2.52, 0.38, "velvet_cream", 4),
                                         (2.89, 0.36, "velvet_sand", -3), (3.28, 0.40, "velvet_cream", 6)), 1):
    pil = soft_box((wid, 0.05, wid), 0.022, puff=0.055, axis=1, sides=(-1, 1), pinch=0.07)
    pil.apply_transform(trimesh.transformations.rotation_matrix(math.radians(-16), [1, 0, 0]))
    pil.apply_transform(trimesh.transformations.rotation_matrix(math.radians(yaw), [0, 0, 1]))
    lo, hi = pil.bounds
    pil.apply_translation([dc - (lo[0] + hi[0]) / 2, 5.546 - hi[1], B["seat"] - 0.015 - lo[2]])
    add(mesh_el(f"bench_pillow_{j}", mat, "bench", pil, plan=False))
MODULES.append(dict(id="bench_1w", wall="sitting-room wall (owner's 1W spot)", kind="built-in bench sofa", width=round(B["d1"] - B["d0"], 3),
                    height=B["seat"], depth=round(B["w1"] - B["w0"], 3), a0=B["d0"], a1=B["d1"],
                    front="taupe_matt: pair of 250 doors, 2 drawers 600, pair of 250 doors; walnut top 30 mm",
                    hinge="each pair opens from the middle (outer hinges)",
                    contents="seat 0.47 (cushion 80 mm on the walnut board at 0.39); storage: table linen, trays, kids' things; "
                             "4 loose cushions 360-400"))

# horizon painting over the bench, on its centre line (it moved with the bench from the window axis)
PW = dict(d0=BENCH_C - 0.56, d1=BENCH_C + 0.56, z0=1.22, z1=1.78)
add(box("decor_painting_frame", "bronze_dark", "decor", PW["d0"] - 0.015, PW["d1"] + 0.015, 5.515, 5.548, PW["z0"] - 0.015, PW["z1"] + 0.015, plan=False))
add(surf("decor_painting_canvas", "canvas_horizon", "decor", "w", 5.5135, -1, sbox(PW["d0"], PW["z0"], PW["d1"], PW["z1"]),
         dict(a0=PW["d1"], b0=PW["z0"], su=-1.12, sv=0.56)))
add(box("light_painting", "bronze_brushed", "light", BENCH_C - 0.35, BENCH_C + 0.35, 5.44, 5.50, PW["z1"] + 0.10, PW["z1"] + 0.13, plan=False))
add(box("light_painting_lens", "light_diffuser", "light", BENCH_C - 0.33, BENCH_C + 0.33, 5.445, 5.495, PW["z1"] + 0.098, PW["z1"] + 0.10, plan=False))
# end-wall artwork over the counter (0.70 square, centred on the counter between the larder and the fridges)
AWC = (TU["w1"] + 2.37) / 2
AW = dict(w0=AWC - 0.35, w1=AWC + 0.35, z0=1.36, z1=2.06)
add(box("decor_art_frame", "bronze_dark", "decor", 7.225, 7.257, AW["w0"] - 0.015, AW["w1"] + 0.015, AW["z0"] - 0.015, AW["z1"] + 0.015, plan=False))
add(surf("decor_art_canvas", "canvas_art", "decor", "d", 7.2235, -1, sbox(AW["w0"], AW["z0"], AW["w1"], AW["z1"]),
         dict(a0=AW["w0"] - 0.15, b0=AW["z0"], su=1.00, sv=0.70)))     # the middle 0.70 of the 1.00 x 0.70 canvas
add(box("light_art_end_wall", "bronze_brushed", "light", 7.15, 7.21, AWC - 0.25, AWC + 0.25, AW["z1"] + 0.10, AW["z1"] + 0.13, plan=False))
add(box("light_art_end_wall_lens", "light_diffuser", "light", 7.152, 7.208, AWC - 0.23, AWC + 0.23, AW["z1"] + 0.098, AW["z1"] + 0.10, plan=False))
# island styling: lemons in a ceramic bowl, olive branches in a tall vase, an oak board
add(cyl("decor_bowl", "ceramic_cream", "decor", 3.98, 2.50, 0.16, TOP, TOP + 0.07, plan=False))
for k, (dd, wwk) in enumerate(((3.93, 2.47), (4.02, 2.53), (3.99, 2.44), (3.92, 2.55), (4.06, 2.46)), 1):
    add(sphere(f"decor_lemon_{k}", "lemon", "decor", dd, wwk, TOP + 0.085, 0.037, plan=False))
add(cyl("decor_vase", "ceramic_taupe", "decor", 2.92, 2.46, 0.07, TOP, TOP + 0.30, plan=False))
add(mesh_el("decor_olive_branches", "olive_green", "decor", olive_branches(2.92, 2.46, TOP + 0.30, rng), plan=False))
add(box("decor_board", "oak_board", "decor", 2.28, 2.70, 2.14, 2.42, TOP, TOP + 0.025, plan=False))
# coffee corner on the end counter
CM = dict(d0=6.93, d1=7.20, w0=1.60, w1=1.86)
add(box("decor_coffee_machine", "appliance_champ", "decor", CM["d0"] + 0.04, CM["d1"], CM["w0"], CM["w1"], TOP + 0.025, TOP + 0.34, plan=False))
add(box("decor_coffee_machine_tray", "bronze_dark", "decor", CM["d0"], CM["d1"], CM["w0"] + 0.01, CM["w1"] - 0.01, TOP, TOP + 0.025, plan=False))
add(box("decor_coffee_machine_head", "appliance_champ", "decor", CM["d0"], CM["d0"] + 0.04, CM["w0"], CM["w1"], TOP + 0.24, TOP + 0.34, plan=False))
add(box("decor_coffee_machine_recess", "appliance_glass", "decor", CM["d0"] + 0.035, CM["d0"] + 0.041, CM["w0"] + 0.02, CM["w1"] - 0.02, TOP + 0.03, TOP + 0.235, plan=False))
add(cyl("decor_coffee_machine_group", "bronze_brushed", "decor", CM["d0"] + 0.02, (CM["w0"] + CM["w1"]) / 2, 0.03, TOP + 0.19, TOP + 0.24, plan=False))
add(box("decor_coffee_machine_handle", "bronze_dark", "decor", CM["d0"] - 0.10, CM["d0"] + 0.01, (CM["w0"] + CM["w1"]) / 2 - 0.011, (CM["w0"] + CM["w1"]) / 2 + 0.011, TOP + 0.20, TOP + 0.218, plan=False))
add(cyl("decor_coffee_cup", "ceramic_cream", "decor", CM["d0"] + 0.03, 1.67, 0.03, TOP + 0.025, TOP + 0.085, plan=False))
add(cyl("decor_coffee_cup_2", "ceramic_cream", "decor", CM["d0"] + 0.03, 1.79, 0.03, TOP + 0.025, TOP + 0.085, plan=False))
add(cyl("decor_kettle", "bronze_brushed", "decor", 6.95, 2.12, 0.08, TOP, TOP + 0.22, plan=False))
add(cyl("decor_jar_end", "ceramic_cream", "decor", 7.05, 2.28, 0.06, TOP, TOP + 0.18, plan=False))

# ---- lights (emissive in the GLB; real lamps in the renders) -------------------------------------
# light line under B4: a slim bronze profile on adjustable rods, kept below 2.76 (L1)
# it runs along the beam's west face, 1 cm clear of it, hung from the ceiling slab: nothing is fixed to or into B4 (Rule 7)
LL = dict(d0=5.12, d1=5.17, w0=0.30, w1=3.95, z0=2.71, z1=2.75)
add(box("light_line_B4", "bronze_brushed", "light", LL["d0"], LL["d1"], LL["w0"], LL["w1"], LL["z0"], LL["z1"]))
add(box("light_line_B4_diffuser", "light_diffuser", "light", LL["d0"] + 0.005, LL["d1"] - 0.005, LL["w0"] + 0.01, LL["w1"] - 0.01, LL["z0"] - 0.002, LL["z0"], plan=False))
for k, wwk in enumerate((0.60, 2.125, 3.65), 1):
    add(cyl(f"light_line_B4_rod_{k}", "bronze_brushed", "light", (LL["d0"] + LL["d1"]) / 2, wwk, 0.004, LL["z1"], ksite.CEILING, plan=False))
# three ribbed amber-glass pendants over the island, on the window axis
def ribbed_shade(d, w, r=0.11, ribs=28, z0=1.66, z1=1.98):
    pts = []
    for k in range(ribs * 6):
        a = 2 * math.pi * k / (ribs * 6)
        rr = r - 0.006 * (1 - abs(math.sin(math.pi * (k % 6) / 6)))
        pts.append((d + rr * math.cos(a), w + rr * math.sin(a)))
    m = trimesh.creation.extrude_polygon(Polygon(pts), z1 - z0)
    m.apply_translation([0, 0, z0])
    return m


for i, d in enumerate(PENDANTS_D, 1):
    p = f"light_pendant_{i}"
    add(mesh_el(p + "_shade", "glass_amber", "light", ribbed_shade(d, 2.42)))
    add(cyl(p + "_bulb", "light_warm", "light", d, 2.42, 0.018, 1.72, 1.92, plan=False))
    add(cyl(p + "_cap", "bronze_brushed", "light", d, 2.42, 0.06, 1.98, 2.01, plan=False))
    add(cyl(p + "_cord", "bronze_dark", "light", d, 2.42, 0.003, 2.01, ksite.CEILING - 0.03, plan=False))
    add(cyl(p + "_rose", "bronze_brushed", "light", d, 2.42, 0.06, ksite.CEILING - 0.03, ksite.CEILING, plan=False))
# surface-mounted ceiling cylinders (warm 2700 K, CRI 95)
DOWN = [(1.00, 1.25), (2.40, 1.20), (4.50, 1.20), (0.75, SINK_W), (1.05, 3.20), (5.80, 1.20), (5.85, 2.75),
        (6.20, 3.55), (1.40, 4.90), (2.90, 4.90), (4.40, 4.90)]
for i, (d, w) in enumerate(DOWN, 1):
    add(cyl(f"light_down_{i:02d}", "bronze_brushed", "light", d, w, 0.045, ksite.CEILING - 0.14, ksite.CEILING, plan=True))
    add(cyl(f"light_down_{i:02d}_lens", "light_diffuser", "light", d, w, 0.035, ksite.CEILING - 0.142, ksite.CEILING - 0.14, plan=False))

# ------------------------------------------------------------------------------------------------
# lighting schedule (for lighting-plan.md and the plan drawing)
# ------------------------------------------------------------------------------------------------
LIGHTS = [
    dict(id="L1", name="Ceiling cylinders", nodes="light_down_01..11", qty=len(DOWN), pos="see plan", h="3.06 bottom (surface)",
         cct="2700 K", cri="95", beam="36°", lm="650 lm each", scenes="Cooking 100 · Daytime 0-30 · Evening 20"),
    dict(id="L2", name="Island pendants, ribbed amber glass", nodes="light_pendant_1..3", qty=3, pos=f"d {PENDANTS_D}, w 2.42",
         h="1.66 bottom (0.75 over the slab)", cct="2400 K", cri="95", beam="diffuse 360°", lm="400 lm each",
         scenes="Cooking 70 · Daytime 0 · Evening 40"),
    dict(id="L3", name="Light line along B4", nodes="light_line_B4", qty=1, pos="d 5.12-5.17 (1 cm off B4's west face), w 0.30-3.95",
         h="2.71-2.75 on 3 rods from the ceiling slab; top below B4's worst 2.78, nothing fixed to the beam", cct="3000 K", cri="90", beam="110° diffused", lm="800 lm/m",
         scenes="Cooking 60 · Daytime 30 · Evening 50"),
    dict(id="L4", name="Lantern screen (behind reeded glass)", nodes="light_screen_lantern", qty=1, pos=f"d 0.05-{SCR['glass_d1'] - 0.01:.2f}, w 4.05",
         h="0.17-2.28", cct="2700 K", cri="90", beam="panel / edge-lit", lm="1200 lm", scenes="Cooking 50 · Daytime 30 · Evening 80"),
    dict(id="L5", name="Under-cabinet strip", nodes="light_under_wallcab", qty=1, pos="d 5.14-7.21, w 0.25", h="1.51",
         cct="3000 K", cri="95", beam="120°", lm="900 lm/m", scenes="Cooking 100 · Daytime 60 · Evening 30"),
    dict(id="L6", name="Hood task light", nodes="light_hood_task", qty=1, pos=f"d {GAS_D - 0.38:.2f}-{GAS_D + 0.38:.2f}", h="1.61",
         cct="3000 K", cri="95", beam="wide", lm="2 x 400 lm", scenes="Cooking 100 · Daytime 0 · Evening 0"),
    dict(id="L7", name="Uplight on the 2.35 tops", nodes="light_up_*", qty=5, pos="larder, heater unit, fridge bridge, wall cupboards, screen",
         h="2.35 (on top, facing up)", cct="2700 K", cri="90", beam="120°", lm="500 lm/m", scenes="Cooking 30 · Daytime 0 · Evening 70"),
    dict(id="L8", name="Display cabinets inside", nodes="light_wallcab_window_wall_01/04_inside", qty=2, pos="d 5.13-5.72, 6.93-7.22",
         h="2.32", cct="2700 K", cri="95", beam="120°", lm="300 lm/m", scenes="Cooking 30 · Daytime 30 · Evening 80"),
    dict(id="L9", name="Toe-kick and island glow", nodes="light_toe_*, light_island_slab", qty=6, pos="the three runs, the island plinth, the bench plinth + under the slab",
         h="0.01 / 0.83", cct="2700 K", cri="90", beam="120°", lm="200 lm/m", scenes="Cooking 0 · Daytime 0 · Evening 60 (night path 10)"),
    dict(id="L10", name="Screen niche", nodes="light_screen_niche", qty=1, pos=f"d 0.66-1.02, w {SCR['w0'] + 0.03:.2f}", h="2.25",
         cct="2700 K", cri="95", beam="60°", lm="250 lm", scenes="Cooking 60 · Daytime 30 · Evening 70"),
    dict(id="L11", name="Picture lights", nodes="light_painting, light_art_end_wall", qty=2, pos="over the bench painting + end-wall art",
         h="1.95 / 2.10", cct="2700 K", cri="97", beam="wall-wash", lm="350 lm each", scenes="Cooking 0 · Daytime 20 · Evening 60"),
    dict(id="L12", name="Hood shelves, under-shelf lines", nodes="light_shelf_hood_*", qty=6,
         pos=f"d {SHELF['left'][0]:.2f}-{SHELF['left'][1]:.2f} and {SHELF['right'][0]:.2f}-{SHELF['right'][1]:.2f}, w 0.19",
         h=" / ".join(f"{t - 0.03:.2f}" for t in SHELF["tops"]), cct="2700 K", cri="95", beam="60° down", lm="250 lm/m",
         scenes="Cooking 40 · Daytime 0 · Evening 70"),
]

# ------------------------------------------------------------------------------------------------
# export + merge + prove the shell is untouched
# ------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    BUILD.mkdir(exist_ok=True)
    design_glb = BUILD / "design.glb"
    export_glb(E, MATS, str(design_glb))
    out = ROOT / "kitchen-design.glb"
    merge_glb(str(SHELL), str(design_glb), str(out))
    ok, n = shell_identical(str(SHELL), str(out))
    meta = dict(gas_d=GAS_D, sink_w=SINK_W, axis=AXIS, island_top=list(ISLAND_TOP.bounds), island_r=0.20,
                island_slab=ISLAND_SLAB, island_body=IB, stools_d=STOOLS_D, stool_w=STOOL_W, pendants_d=PENDANTS_D,
                F1=F1, F2=F2, housing_front=HOUSING_FRONT, hob=HOB, hood=HOOD, sink_bowl=SINK_BOWL, screen=SCR,
                tall_unit=TU, heater_unit=TH, bench=BENCH, shelf=SHELF, coffee=CM, light_line=LL, downlights=DOWN, painting=PW, art=AW, modules=MODULES, lights=LIGHTS,
                window_run=WIN, hall_run=HALL, end_run=END, island_run=ISL, wallcabs=WC,
                n_elements=len(E), shell_identical=ok, shell_meshes_checked=n)
    (BUILD / "design.json").write_text(json.dumps(meta, indent=1, default=float))
    print(f"elements {len(E)}  design.glb {design_glb.stat().st_size // 1024} KB  kitchen-design.glb {out.stat().st_size // 1024} KB")
    print(f"shell identical: {ok} ({n} meshes compared byte for byte)")
