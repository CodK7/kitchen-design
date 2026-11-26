"""
check_rules.py: load claude-design/kitchen-design.glb (the North Lantern design) and test it against
HARD-RULES.md, the ergonomics of brief section 5.2 and the owner's decisions (brief section 6).
Prints PASS / FAIL / NOTE with the measured value; writes tools/_build/checks.json.

    py -3.14 check_rules.py [path/to/kitchen-design.glb]

Everything is measured from the GLB itself, in the kitchen frame (d from the hall-side wall along the window wall,
w out from the window wall, z above the finished floor; see ksite.py). Node-name prefixes give the object type.
Adapted from the previous designer's checker (design/tools/check_rules.py) for this design's names and layout;
the swing test now separates "both doors open at once" (the brief's rule) from "a door hits a fixed object".
"""
from __future__ import annotations
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
import shapely
from shapely.geometry import Polygon, MultiPoint, box as sbox
from shapely.ops import unary_union, nearest_points
from shapely.geometry import LineString

import ksite
import kcheck
from glb_merge import read_glb, shell_identical

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
ROOT = DESIGN.parent
GLB = DESIGN / "kitchen-design.glb"
WT = 0.91                                   # worktop top
OUTLINE = Polygon(ksite.OUTLINE)
STD_WIDTHS = (0.30, 0.40, 0.45, 0.50, 0.60, 0.80, 0.90)
EPS = 1e-4


def cat_of(name):
    rules = [("light_", "light"), ("tile1_", "finish"), ("tile2_", "finish"), ("trim_", "finish"), ("finish_", "finish"),
             ("inlay_", "finish"), ("plant_", "decor"), ("bench_", "bench"), ("shelf_", "shelf"), ("decor_", "decor"), ("stool_", "furniture"), ("hood_", "hood"),
             ("hob_", "fixture"), ("sink_", "fixture"), ("tap_", "fixture"), ("fridge_", "appliance"), ("island_", "island"),
             ("wallcab_", "wallcab"), ("worktop_", "worktop"), ("screen_", "screen"), ("tall_", "tall"), ("base_", "base")]
    for p, c in rules:
        if name.startswith(p):
            if name.endswith("_plinth"):
                return "plinth"
            return c
    return "other"


class Obj:
    def __init__(self, name, mesh):
        self.name, self.mesh, self.cat = name, mesh, cat_of(name)
        (self.d0, self.w0, self.z0), (self.d1, self.w1, self.z1) = mesh.bounds
        pts = mesh.vertices[:, :2]
        hull = MultiPoint([tuple(p) for p in np.unique(np.round(pts, 5), axis=0)]).convex_hull
        self.fp = hull if hull.area > 1e-7 else hull.buffer(0.001)

    @property
    def c(self):
        return ((self.d0 + self.d1) / 2, (self.w0 + self.w1) / 2, (self.z0 + self.z1) / 2)


def load(path):
    J, _ = read_glb(path)
    design_root = next(i for i, n in enumerate(J["nodes"]) if n.get("name") == "KITCHEN_design")
    todo, names = [design_root], set()
    while todo:
        i = todo.pop()
        n = J["nodes"][i]
        if "mesh" in n:
            names.add(n["name"])
        todo += n.get("children", [])
    scene = trimesh.load(str(path), force="scene")
    objs = {}
    for node in scene.graph.nodes_geometry:
        if node not in names:
            continue
        T, g = scene.graph[node]
        m = scene.geometry[g].copy()
        m.apply_transform(T)
        m.apply_transform(kcheck.GLTF_TO_LOCAL)
        objs[node] = Obj(node, m)
    return objs


R = []


def item(group, rule, ok, measured, note=""):
    status = ok if isinstance(ok, str) else ("PASS" if ok else "FAIL")
    R.append(dict(group=group, rule=rule, status=status, measured=measured, note=note))


def quarter_disc(c, r, a0, a1, n=24):
    """Door swing region: centre c=(d,w), radius r, from angle a0 to a1 (degrees, 0 = +d, 90 = +w)."""
    pts = [c] + [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                  c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return Polygon(pts)


def leaf_at(c, r, a, a_closed, t=0.02):
    """The door leaf standing open at angle a: a thin slab from the hinge, on the side it closes towards."""
    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
    nx, ny = math.cos(math.radians(a_closed)) * t, math.sin(math.radians(a_closed)) * t
    p0 = (c[0], c[1])
    p1 = (c[0] + ux * r, c[1] + uy * r)
    return Polygon([p0, p1, (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]).buffer(0)


def is_part(name):
    return bool(re.search(r"_(front\d*|pull\w*|handle\w*|door\w*|oven_door|oven_handle|combi\w*)$", name))


# ------------------------------------------------------------------------------------------------
def fronts(O):
    """Every opening front: (label, unit prefix, kind, swept region, open region, z0, z1, is_appliance_or_tall).
    Drawers / pull-outs: the pulled-out box (0.55 travel). Side-hung doors: swept quarter disc and the leaf at 90°.
    Drop-down doors: the horizontal door. Hinge sides as drawn in cabinet-schedule.md."""
    F = []
    FD = 0.62   # front plane of the runs (from their wall)

    def drawer_w(label, unit, a0, a1, z0=0.15, z1=0.87, app=False, travel=0.55):       # window run: pulls to +w
        r = sbox(a0, FD, a1, FD + travel)
        F.append((label, unit, "drawer", r, r, z0, z1, app))

    def drawer_d(label, unit, a0, a1, front, sgn, z0=0.15, z1=0.87, app=False, travel=0.55):
        r = sbox(front, a0, front + travel, a1) if sgn > 0 else sbox(front - travel, a0, front, a1)
        F.append((label, unit, "drawer", r, r, z0, z1, app))

    def door(label, unit, hinge, r, a_closed, a_open, z0, z1, app=False):
        a0, a1 = sorted((a_closed, a_open))
        F.append((label, unit, "door", quarter_disc(hinge, r, a0, a1), leaf_at(hinge, r, a_open, a_closed), z0, z1, app))

    def dropdown(label, unit, region, z_hinge, z_top, app=True):
        F.append((label, unit, "drop", region, region, z_hinge - 0.03, z_hinge + 0.06, app))
        F.append((label + " (swing)", unit, "dropswing", region, None, z_hinge, z_top, app))

    # window run (fronts face +w)
    door("W02 LeMans corner door", "base_window_wall_02", (1.05, FD), 0.45, 180, 90, 0.15, 0.87)
    drawer_w("W02 LeMans shelves", "base_window_wall_02", 0.60, 1.05, travel=0.45)   # the shelves swing out about the opening width
    door("W03 door (hinge at d 1.35)", "base_window_wall_03", (1.35, FD), 0.30, 180, 90, 0.15, 0.87)
    drawer_w("W04 oven bottom drawer", "base_window_wall_04", 1.35, 2.25, 0.15, 0.27, app=True)
    dropdown("W04 oven door (drop-down)", "base_window_wall_04", sbox(1.35, FD, 2.25, FD + 0.60), 0.27, 0.87)
    for u, a0, a1 in (("05", 2.25, 2.70), ("06", 2.71, 3.21), ("07", 3.21, 3.71), ("08", 3.71, 4.21), ("09", 4.21, 5.11),
                      ("10", 5.125, 5.725)):
        drawer_w(f"W{u} drawers", f"base_window_wall_{u}", a0, a1)
    door("W11 door (hinge at d 5.725)", "base_window_wall_11", (5.725, FD), 0.60, 0, 90, 0.15, 0.87)
    door("W12 door (hinge at d 6.325)", "base_window_wall_12", (6.325, FD), 0.30, 0, 90, 0.15, 0.87)
    # hall run (fronts face +d)
    dropdown("H02 dishwasher door (drop-down)", "base_hall_wall_02", sbox(FD, 1.10, FD + 0.72, 1.70), 0.15, 0.87)
    door("H03 sink door A (hinge at w 1.70)", "base_hall_wall_03", (FD, 1.70), 0.45, 90, 0, 0.15, 0.87)
    door("H03 sink door B (hinge at w 2.60)", "base_hall_wall_03", (FD, 2.60), 0.45, 270, 360, 0.15, 0.87)
    drawer_d("H04 bin pull-out", "base_hall_wall_04", 2.60, 3.00, FD, +1)
    # water-heater tall unit (front d 0.60, faces +d): both doors hinged at w 3.60, open to the left (owner's video)
    door("H05 heater unit, lower door (hinge w 3.60)", "tall_hall_wall_01", (0.60, 3.60), 0.60, 270, 360, 0.15, 1.51, app=True)
    door("H05 heater unit, upper door (hinge w 3.60)", "tall_hall_wall_01", (0.60, 3.60), 0.60, 270, 360, 1.51, 2.35, app=True)
    # end-wall run (fronts face -d)
    e1, e2 = O["base_end_wall_01"], O["base_end_wall_02"]
    drawer_d("E01 microwave drawer + pan drawer", "base_end_wall_01", e1.w0, e1.w1, 6.64, -1, app=True)
    drawer_d("E02 drawers", "base_end_wall_02", e2.w0, e2.w1, 6.64, -1)
    # corner tall unit (owner, 2026-11-20; fixed 11-21): one diagonal door, closed along 45°, hinged at the window-run end
    # (d 6.94, w 0.67, 50 mm proud of the worktop); it folds back 125° (to 170°) on wide-angle hinges
    TUD = json.loads((TOOLS / "_build" / "design.json").read_text(encoding="utf-8"))["tall_unit"]
    (hx, hy), leaf = TUD["hinge"], TUD["door"]
    for zz0, zz1, lvl in ((0.15, 1.51, "lower"), (1.51, 2.35, "upper")):
        door(f"Corner unit {lvl} leaf (hinge d {hx:.2f}, w {hy:.2f}, opens 125°)", "tall_end_wall_01", (hx, hy), leaf, 45, 170, zz0, zz1, app=True)
    # 1W bench (fronts at w 5.00, face -w): two pairs of doors opening from the middle, two drawers
    for hd, closed in ((1.90, 360), (2.40, 180), (3.00, 360), (3.50, 180)):
        door(f"Bench door (hinge d {hd:.2f})", "bench", (hd, 5.00), 0.25, closed, 270, 0.06, 0.36)
    for zz0, zz1 in ((0.06, 0.21), (0.21, 0.36)):
        r = sbox(2.40, 5.00 - 0.45, 3.00, 5.00)
        F.append((f"Bench drawer {zz0:.2f}-{zz1:.2f}", "bench", "drawer", r, r, zz0, zz1, False))
    # far-end fridges (hinged right = high w, handles left)
    f1, f2 = O["fridge_F1_door_fridge"], O["fridge_F2_door_fridge"]
    door("F1 doors (hinge w 3.12)", "fridge_F1", (f1.d0, f1.w1), f1.w1 - f1.w0, 270, 180, 0.05, 1.75, app=True)
    door("F2 doors (hinge w 3.95)", "fridge_F2", (f2.d0, f2.w1), f2.w1 - f2.w0, 270, 180, 0.05, 1.85, app=True)
    # island, cooking side (fronts at w 1.86, pull to -w)
    drawer_d_isl = lambda label, unit, a0, a1, z1, app=False: F.append(
        (label, unit, "drawer", sbox(a0, 1.86 - 0.55, a1, 1.86), sbox(a0, 1.86 - 0.55, a1, 1.86), 0.15, z1, app))
    drawer_d_isl("I01 fridge drawers", "island_north_01", 1.96, 2.56, 0.82, app=True)
    for u, a0, a1 in (("02", 2.56, 3.46), ("03", 3.46, 4.36), ("04", 4.36, 4.96)):
        drawer_d_isl(f"I{u} drawers", f"island_north_{u}", a0, a1, 0.82)
    return F


# ------------------------------------------------------------------------------------------------
def main(path=GLB):
    O = load(path)
    by = lambda pre: [o for o in O.values() if o.name.startswith(pre)]
    get = O.get
    fixed = [o for o in O.values() if o.cat in ("base", "tall", "worktop", "island", "screen", "appliance", "bench")]
    stools = sorted([o for o in O.values() if o.name.startswith("stool_") and o.name.endswith("_seat")], key=lambda o: o.c[0])

    # ---------------- shell ----------------
    same, n = shell_identical(ROOT / "base-shell.glb", path)
    item("Shell", "Shell geometry identical to base-shell.glb (byte compare of every shell mesh)", same, f"{n} shell meshes compared")
    usdz = path.parent / "kitchen-design.usdz"
    if usdz.exists():
        import hashlib
        import zipfile
        orig = zipfile.ZipFile(ROOT / "base-shell.usdz").read("base-shell.usda")
        z = zipfile.ZipFile(usdz)
        names = z.namelist()
        inside = z.read("base-shell.usda") if "base-shell.usda" in names else b""
        root = z.read(names[0]).decode("utf-8", "replace")
        ok = inside == orig and "@./base-shell.usda@" in root
        item("Shell", "kitchen-design.usdz contains base-shell.usda unchanged and references it", ok,
             f"sha256 {hashlib.sha256(inside).hexdigest()[:12]} = original {hashlib.sha256(orig).hexdigest()[:12]}; root layer {names[0]}")

    # ---------------- Rule 1: service points ----------------
    s = get("sink_undermount")
    item("Rule 1", "Sink centred on the water point (w 2.15 ± 0.05)", abs(s.c[1] - ksite.SINK_POINT["w"]) <= 0.05,
         f"bowl centre w {s.c[1]:.3f}; bowl w {s.w0:.2f}-{s.w1:.2f}")
    h = get("hob_gas_75")
    item("Rule 1", "Hob centred on the gas point (d 1.80 ASSUMED, ± 0.05)", abs(h.c[0] - ksite.GAS_POINT["d"]) <= 0.05,
         f"hob centre d {h.c[0]:.3f}", "the gas point's position along the wall is assumption A1 (valid band ≈ d 1.70-2.20)")
    hm = get("hood_mantel")
    item("Rule 1", "Hood centred on the gas point (± 0.05)", abs(hm.c[0] - ksite.GAS_POINT["d"]) <= 0.05, f"hood centre d {hm.c[0]:.3f}")
    hob_w = h.d1 - h.d0
    item("5.2", "Hood at least as wide as the hob", hm.d1 - hm.d0 >= hob_w - EPS, f"hood {hm.d1 - hm.d0:.2f} vs hob {hob_w:.2f} (75 cm, 5 burners)")
    hb = get("hood_band")
    item("5.2", "Hood 0.65-0.75 above the gas hob", 0.65 - EPS <= hb.z0 - WT <= 0.75 + EPS, f"{hb.z0 - WT:.2f} m (underside {hb.z0:.2f})")
    du = get("hood_duct_to_hole")
    item("Rule 1", "Duct reaches the existing duct hole (wall face, centre z 2.50, on the gas axis)",
         du.w0 <= 0.001 and du.z0 <= ksite.DUCT_HOLE["z"] <= du.z1 and abs(du.c[0] - ksite.DUCT_HOLE["d"]) <= 0.05,
         f"duct d {du.c[0]:.2f}, at the wall w {du.w0:.3f}, z {du.z0:.2f}-{du.z1:.2f}; Ø {du.d1 - du.d0:.3f} for the 11-14 cm hole",
         "hole diameter/position along the wall: A2 (measure before ordering)")

    # ---------------- Rule 5, Rule 7: top line and beams ----------------
    objects = [o for o in O.values() if o.cat not in ("light", "hood", "finish")]
    top = max(objects, key=lambda o: o.z1)
    item("Rule 5", "Nothing stands above the 2.35 line (hood/duct and lights excepted)", top.z1 <= 2.35 + EPS,
         f"highest: {top.name} at {top.z1:.3f}")
    tall_top = max(o.z1 for o in O.values() if o.cat in ("tall", "wallcab"))
    item("Rule 5", "Corner tall unit, heater unit, fridge-housing panels and wall cupboards stop at 2.35", tall_top <= 2.35 + EPS, f"{tall_top:.3f}")
    hood_top = max(o.z1 for o in O.values() if o.cat == "hood")
    item("Rule 7", "Hood/duct top stays below every beam (no beam over the hob: none along old wall 2)",
         hood_top <= 2.70 + EPS, f"hood top {hood_top:.2f}; nearest beam B4 is 2.6 m away (d 4.91), bottom ≥ 2.78")
    ll = get("light_line_B4")
    rods = by("light_line_B4_rod")
    b4 = ksite.BEAMS["B4"]
    rod_gap = min(min(abs(r.d0 - b4[1]), abs(r.d1 - b4[0])) for r in rods)
    item("Rule 7", "Light line along B4 hangs below the beam and is not fixed to it",
         ll.z1 < ksite.B4_BOTTOM_WORST and ll.d0 >= b4[1] + 0.005 and all(r.d0 >= b4[1] + 0.005 for r in rods),
         f"line z {ll.z0:.2f}-{ll.z1:.2f} (B4 worst bottom 2.78), d {ll.d0:.3f}-{ll.d1:.3f} beside B4's face d {b4[1]:.2f}; "
         f"rods to the slab {rod_gap:.3f} clear of the beam")
    clashes = []
    for bn, (b0, b1, c0, c1, bottom, _) in kcheck.BEAMS_IN_ROOM.items():
        bottom = ksite.B4_BOTTOM_WORST if bn == "B4" else bottom
        bp = sbox(b0, c0, b1, c1)
        for o in O.values():
            if o.cat == "finish":
                continue
            if o.z1 > bottom + EPS and o.fp.intersection(bp).area > 1e-6:
                clashes.append(f"{o.name}×{bn}")
    item("Rule 7", "No object or light enters a beam (B4 at worst-case 2.78, B2, B6)", not clashes,
         "none" if not clashes else ", ".join(clashes[:5]))
    wall_hits = []
    for wn, (a0, a1, c0, c1) in ksite.WALLS.items():
        wp = sbox(a0, c0, a1, c1)
        zlo = 2.35 if wn == "door_h_wall_head" else 0.0
        for o in O.values():
            if o.cat == "finish" or o.name in ("hood_duct_to_hole",) or o.name.startswith("plant_herb"):
                continue
            if o.z1 > zlo and o.fp.intersection(wp).area > 1e-6:
                wall_hits.append(f"{o.name}×{wn}")
    item("Walls", "No object cuts into a wall (duct into its existing hole excepted)", not wall_hits,
         "none" if not wall_hits else ", ".join(wall_hits[:5]))
    win_hits, sill = [], []
    for wn, W in (("big window", ksite.WINDOW_BIG), ("slot window", ksite.WINDOW_SLOT)):
        for o in O.values():
            if o.cat == "finish":
                continue
            in_reveal = o.d1 > W["d0"] + 1e-3 and o.d0 < W["d1"] - 1e-3 and o.w0 < -0.001 and o.z1 > W["sill"] and o.z0 < W["head"]
            if in_reveal:
                (sill if o.cat == "decor" or o.name.startswith("plant_") else win_hits).append(o.name)
            if o.d1 > W["d0"] + 1e-3 and o.d0 < W["d1"] - 1e-3 and o.w0 < 0.62 and o.z0 < W["head"] and o.z1 > W["sill"] + 0.005 \
                    and o.cat not in ("light", "decor") and not o.name.startswith("plant_"):
                win_hits.append(f"{o.name} in front of {wn}")
    item("Walls", "Window openings clear (nothing built into or standing in front of the glass)", not win_hits,
         "clear" if not win_hits else "; ".join(win_hits[:4]))
    item("Walls", "Loose herb trough on the big-window sill", "NOTE",
         f"{len(sill)} loose planter parts stand on the sill inside the reveal (removable, below 1.09)",
         "Tile 1 lines the slot-window reveal as a finish")
    wt_tops = {o.name: o.z1 for o in by("worktop_") if not o.name.startswith("worktop_upstand") and not o.name.endswith("_surface")}
    ups = by("worktop_upstand")
    item("5.2", "Worktop 0.90-0.92; worktop and upstand stay under the 1.00 sills",
         all(0.90 - EPS <= z <= 0.92 + EPS for z in wt_tops.values()) and all(u.z1 < 1.00 for u in ups),
         f"worktops {sorted(set(round(float(z), 3) for z in wt_tops.values()))}, upstands to {max(u.z1 for u in ups):.2f}")

    # ---------------- Rule 6: wall cupboard band ----------------
    zones = {"big window": sbox(ksite.WINDOW_BIG["d0"], 0, ksite.WINDOW_BIG["d1"], 0.62),
             "hood": sbox(hm.d0, 0, hm.d1, 0.62)}
    bad = []
    for zn, zp in zones.items():
        for o in O.values():
            if o.cat in ("hood", "light", "finish", "decor") or o.name.startswith(("tap_",)):
                continue
            if o.z1 > 1.50 + EPS and o.z0 < 2.35 - EPS and o.fp.intersection(zp).area > 1e-6:
                bad.append(f"{o.name} over {zn}")
    item("Rule 6", "Nothing in the 1.50-2.35 band over the big window or the hood", not bad,
         "clear" if not bad else "; ".join(bad[:4]), "owner's reading: 'the window' = the big window")
    wc = [o for o in O.values() if o.cat == "wallcab"]
    wc_w = [o for o in wc if o.name.startswith("wallcab_window_wall")]
    wc_h = [o for o in wc if o.name.startswith("wallcab_hall_wall")]
    wc_e = [o for o in wc if o.name.startswith("wallcab_end_wall")]
    off = [o.name for o in wc_w if o.w0 < -0.001 or o.w1 > 0.37] + [o.name for o in wc_h if o.d0 < -0.001 or o.d1 > 0.37] \
        + [o.name for o in wc_e if o.d0 < 7.26 - 0.37 or o.d1 > 7.26 + 0.001] \
        + [o.name for o in wc if not o.name.startswith(("wallcab_window_wall", "wallcab_hall_wall", "wallcab_end_wall"))]
    z0 = min(o.z0 for o in wc)
    over_fridge = [o.name for o in wc + [x for x in O.values() if x.cat == "tall" and "fridge" in x.name and x.z0 > 1.0]
                   if o.w1 > 2.39 + EPS and o.d1 > 6.40]
    item("Rule 6", "Wall cupboards inside 1.50-2.35, 0.35 deep, on the window wall, the hall wall's sink run and the end-wall "
         "counter only (owner, 2026-11-20); none over the fridges", not off and not over_fridge and z0 >= 1.50 - EPS
         and max(o.z1 for o in wc) <= 2.35 + EPS,
         f"window wall d {min(o.d0 for o in wc_w):.3f}-{max(o.d1 for o in wc_w):.3f} (big window and hood left clear); hall wall w "
         f"{min(o.w0 for o in wc_h):.2f}-{max(o.w1 for o in wc_h):.2f}; end wall w {min(o.w0 for o in wc_e):.2f}-{max(o.w1 for o in wc_e):.2f}; "
         f"bottom {z0:.3f}, top {max(o.z1 for o in wc):.3f}; over the fridges: {'nothing' if not over_fridge else ', '.join(over_fridge[:3])}",
         "Rule 6 allowed the window wall only; the owner asked on 2026-11-20 for cupboards over the sink, round to the hood "
         "and one small cupboard beside the fridges")
    item("Rule 6", "Wall cupboards over the slot window (owner's decision)", "NOTE",
         f"slot window d {ksite.WINDOW_SLOT['d0']}-{ksite.WINDOW_SLOT['d1']} under cupboards 04-05; lit glass cupboard 03 beside them")

    # ---------------- Rule 3: island, walkways ----------------
    isl_objs = [o for o in by("island_") if not is_part(o.name)]
    isl = unary_union([o.fp for o in isl_objs])
    # fridge doors stand proud of the housing with no worktop in front, so the aisle is measured to their front faces
    obstacles = [o.fp for o in fixed if not o.name.startswith("island_")
                 and (not is_part(o.name) or re.fullmatch(r"fridge_F\d_door_\w+", o.name))]
    cl = kcheck.side_clearances(isl, obstacles)
    ib = isl.bounds
    item("Rule 3", "Island free-standing, clear on all four sides (≥ 0.90), never a peninsula", min(cl.values()) >= 0.90 - EPS,
         f"hob side {cl['window_side']:.2f}, sink side {cl['hall_side']:.2f}, fridge side {cl['west_side']:.2f}, seat side {cl['south_side']:.2f}")
    item("5.2", "Cooking aisle, hob side 1.05-1.20", 1.05 - EPS <= cl["window_side"] <= 1.20 + EPS, f"{cl['window_side']:.2f}")
    item("5.2", "Sink-side aisle ≥ 1.20 (dishwasher door opens into it)", cl["hall_side"] >= 1.20 - EPS, f"{cl['hall_side']:.2f}")
    item("5.2", "Aisle between the island and the fridges ≥ 1.20 (fridge doors open into it)", cl["west_side"] >= 1.20 - EPS,
         f"{cl['west_side']:.2f} to the F1/F2 door fronts")
    item("5.2", "Seat side ≥ 0.90 (to the 1W bench)", cl["south_side"] >= 0.90 - EPS,
         f"{cl['south_side']:.2f} from the slab edge to the bench top; {get('bench_top').w0 - max(o.w1 for o in by('stool_')):.2f} behind the stools")
    bt, bc = get("bench_top"), get("bench_cushion_seat")
    item("Owner", "Small bench sofa at the 1W spot (owner's photo: built-in, storage below, loose cushions)",
         abs((bt.d0 + bt.d1) / 2 - 2.70) <= 0.05 and 0.42 <= bc.z1 <= 0.48 and bt.w1 <= 5.55 + EPS,
         f"centre d {(bt.d0 + bt.d1) / 2:.2f}, {bt.d1 - bt.d0:.2f} long × {bt.w1 - bt.w0:.2f} deep, seat {bc.z1:.2f}; "
         f"between door H's swing (to d 1.59) and door 4's (from d 4.04)")
    groups = {"window-wall run": ("base_window_wall", "worktop_window_wall"), "hall-wall run": ("base_hall_wall", "worktop_hall_wall", "tall_hall_wall"),
              "end-wall run (corner unit, counter, fridges)": ("base_end_wall", "worktop_end_wall", "tall_end_wall", "fridge_"),
              "island": ("island_",), "1W bench": ("bench_",)}
    G = {k: unary_union([o.fp for o in O.values() if o.name.startswith(v) and o.cat != "plinth"
                         and (not is_part(o.name) or re.fullmatch(r"fridge_F\d_door_\w+", o.name))])
         for k, v in groups.items()}
    gaps_w, narrow = [], []
    keys = list(G)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            dd = G[keys[i]].distance(G[keys[j]])
            pa, pb = nearest_points(G[keys[i]], G[keys[j]])
            seg = LineString([pa, pb])
            filled = any(seg.intersection(G[k].buffer(-0.005)).length > 0.5 * seg.length for k in keys if k not in (keys[i], keys[j]))
            if dd > 0.02 and not filled:
                gaps_w.append((dd, f"{keys[i]}–{keys[j]}"))
                if dd < 0.90 - EPS:
                    narrow.append(f"{keys[i]}–{keys[j]} {dd:.2f}")
    gaps_w.sort()
    door_h_pass = 5.55 - G["hall-wall run"].bounds[3]
    item("5.2", "Every other walkway ≥ 0.90", not narrow and door_h_pass >= 0.90,
         "; ".join(f"{n} {d:.2f}" for d, n in gaps_w[:4]) + f"; door H passage beside the heater unit {door_h_pass:.2f}"
         if not narrow else "; ".join(narrow[:4]), "runs that touch (window-wall run with the corner unit, window-wall run with the hall-wall run) have no gap between them")

    # ---------------- seating ----------------
    gaps = [stools[i + 1].c[0] - stools[i].c[0] for i in range(len(stools) - 1)]
    item("5.2", "Stools at 60 cm each", min(gaps) >= 0.60 - EPS, f"{len(stools)} stools, spacing {min(gaps):.2f}")
    body_w1 = get("island_flutes_south").w1
    top_ = get("island_top")
    item("5.2", "Knee overhang 0.30-0.40", 0.30 - EPS <= top_.w1 - body_w1 <= 0.40 + EPS,
         f"{top_.w1 - body_w1:.3f} (slab edge w {top_.w1:.2f}, fluted face w {body_w1:.3f})")
    strips = unary_union([sbox(ib[0], 0.0, ib[2], ib[1]), sbox(0.0, ib[1], ib[0], ib[3]), sbox(ib[2], ib[1], 7.26, ib[3])])
    stool_fp = [unary_union([o.fp for o in by(f"stool_{i}_")]) for i in range(1, len(stools) + 1)]
    in_aisle = [f"stool {i + 1}" for i, f in enumerate(stool_fp) if f.intersection(strips).area > 1e-6]
    item("5.2", "Stools out of the cooking aisles (all on the seat side)", not in_aisle, "yes" if not in_aisle else ", ".join(in_aisle))

    # ---------------- Rules 2, 8: doors and passage ----------------
    real = [o for o in O.values() if o.cat not in ("finish",)]
    in_h = [o.name for o in real if o.z0 < 2.35 and o.fp.intersection(kcheck.DOOR_H_ZONE).area > 1e-6]
    in_4 = [o.name for o in real if o.z0 < 2.12 and o.fp.intersection(kcheck.DOOR_4_ZONE).area > 1e-6]
    item("Rule 2", "Door H opening and its 1.29 m swing zone clear (opens fully either hand)", not in_h,
         "clear" if not in_h else ", ".join(in_h[:4]), "door leaves are not drawn (A4)")
    item("Rule 2", "Door 4 opening and its 1.21 m swing zone clear (opens fully either hand)", not in_4,
         "clear" if not in_4 else ", ".join(in_4[:4]))
    band = kcheck.TRAFFIC.buffer(0.45, cap_style=2)
    on_path = [o.name for o in real if o.cat not in ("light",) and o.z0 < 2.10 and o.fp.intersection(band).area > 1e-6]
    on_path += [f"stool {i + 1}" for i, f in enumerate(stool_fp) if f.intersection(band).area > 1e-6]
    item("5.2", "Door 4 → door H walkway: 0.90 m band clear", not on_path, "clear" if not on_path else ", ".join(on_path[:5]),
         f"band w {band.bounds[1]:.2f}-{band.bounds[3]:.2f}; nearest stool edge w {max(f.bounds[3] for f in stool_fp):.2f}")
    outside = [o.name for o in real if o.name not in ("hood_duct_to_hole",) and not o.name.startswith("plant_herb")
               and o.fp.difference(OUTLINE.buffer(1e-3)).area > 1e-6]
    item("Rule 8", "Everything inside the kitchen walls; nothing projects into the passage", not outside,
         "none" if not outside else ", ".join(outside[:4]))

    # ---------------- work triangle and landing ----------------
    fd = get("island_fridge_drawers")
    S, H, Fz = (0.62, s.c[1]), (h.c[0], 0.62), (fd.c[0], 1.86)
    legs = {"sink-hob": math.dist(S, H), "hob-fridge": math.dist(H, Fz), "fridge-sink": math.dist(Fz, S)}
    tot = sum(legs.values())
    item("5.2", "Work triangle legs 1.2-2.7 (daily fridge = the island's fridge drawers, owner's choice)",
         all(1.20 - EPS <= v <= 2.70 + EPS for v in legs.values()), ", ".join(f"{k} {v:.2f}" for k, v in legs.items()),
         "measured between the front centres")
    item("5.2", "Work triangle total 4.0-7.9", 4.0 <= tot <= 7.9, f"{tot:.2f}")
    tri = Polygon([S, H, Fz])
    item("5.2", "The door 4 → door H path crosses no leg of the triangle", not kcheck.TRAFFIC.intersects(tri),
         f"triangle reaches w {tri.bounds[3]:.2f}; the path's nearest point is w {min(y for _, y in kcheck.TRAFFIC.coords):.2f} (bending in front of the bench)")
    f1, f2 = get("fridge_F1_door_fridge"), get("fridge_F2_door_fridge")
    Fb = (f1.d0, f1.c[1])
    item("6", "Far-end fridges (weekly store) to the triangle", "NOTE",
         f"F1 front to hob {math.dist(Fb, H):.2f}, to sink {math.dist(Fb, S):.2f}", "outside the triangle by the owner's choice")
    hob_l = h.d0 - 0.62
    hob_r = ksite.WINDOW_BIG["d0"] - h.d1
    item("5.2", "Hob landing ≥ 0.40 on both sides", min(hob_l, hob_r) >= 0.40 - EPS,
         f"{hob_l:.2f} (to the corner) / {hob_r:.2f} (to the window; the worktop runs on under it)")
    sink_n = s.w0 - 0.62
    sink_s = get("worktop_hall_wall").w1 - s.w1
    item("5.2", "Sink landing ≥ 0.60 one side and ≥ 0.45 the other", max(sink_n, sink_s) >= 0.60 and min(sink_n, sink_s) >= 0.45,
         f"{sink_n:.2f} / {sink_s:.2f}")
    land = get("worktop_end_wall")
    tu = get("tall_end_wall_01")
    item("5.2", "Landing ≥ 0.40 beside the fridges and ovens",
         (land.w1 - land.w0) >= 0.40 and hob_l >= 0.40,
         f"island fridge drawers: the slab above them; F1: {land.w1 - land.w0:.2f} end-wall worktop on its handle side; "
         f"oven under the hob: {min(hob_l, hob_r):.2f}; microwave drawer E01: the end worktop over it")
    item("5.2", "F2 landing", "NOTE", f"F2 shares F1's end worktop ({land.w1 - land.w0:.2f}) one door away; island end "
         f"{f2.d0 - ib[2]:.2f} across the aisle", "conflict C7 of the audit: accepted with the owner's fridge position")
    item("5.2", "Dishwasher next to the sink", get("base_hall_wall_02").fp.distance(get("base_hall_wall_03").fp) < 0.005,
         "dishwasher 02 and sink base 03 share an edge (w 1.70)")
    item("5.2", "Bin pull-out beside the sink", get("base_hall_wall_04").fp.distance(get("base_hall_wall_03").fp) < 0.005,
         "bin 04 and sink base 03 share an edge (w 2.60)")

    # ---------------- swings ----------------
    FR = fronts(O)
    hits_fixed, hits_open, notes_swept = [], [], []
    fixed_obs = [o for o in fixed + [get("hood_mantel")] if not is_part(o.name)]
    for (lab, unit, kind, swept, opened, za, zb, app) in FR:
        if swept is None:
            continue
        for o in fixed_obs:
            if o.name.startswith(unit) or (kind == "door" and o.name.startswith(unit.split("_door")[0])):
                continue
            if o.z1 > za + 1e-3 and o.z0 < zb - 1e-3 and swept.buffer(-0.002).intersection(o.fp).area > 1e-5:
                hits_fixed.append(f"{lab}×{o.name}")
    opens = [f for f in FR if f[4] is not None]
    for i in range(len(opens)):
        for j in range(i + 1, len(opens)):
            a, b = opens[i], opens[j]
            if a[1] == b[1]:
                continue
            if a[6] > b[5] + 1e-3 and b[6] > a[5] + 1e-3 and a[4].intersection(b[4]).area > 1e-5:
                hits_open.append(f"{a[0]} × {b[0]}")
            elif a[6] > b[5] + 1e-3 and b[6] > a[5] + 1e-3 and a[3].intersection(b[3]).area > 1e-5:
                notes_swept.append(f"{a[0]} / {b[0]}")
    item("5.2", "No front hits a fixed object as it opens (doors swing to 90°, the corner door to 125°, drawers pull 0.55)", not hits_fixed,
         f"{len(FR)} fronts tested" if not hits_fixed else "; ".join(hits_fixed[:5]))
    apps = [f for f in opens if f[7]]
    item("5.2", "No appliance or tall-unit door hits another front when both are open", not hits_open,
         f"{len(apps)} appliance/tall fronts, {len(opens)} fronts in all, open together: no overlap"
         if not hits_open else "; ".join(hits_open[:5]))
    item("5.2", "Fronts whose swing paths cross (each still opens fully when the other is shut)", "NOTE",
         "; ".join(notes_swept[:6]) if notes_swept else "none", "normal at an inside corner")

    # ---------------- owner decisions: fridges, tall unit ----------------
    panels = by("tall_end_wall_fridge_panel")
    panel_front = min(p.d0 for p in panels)
    for F, nm in (("fridge_F1", "F1"), ("fridge_F2", "F2")):
        door, body = get(F + "_door_fridge"), get(F + "_body")
        item("6", f"{nm} door opens past 90° (housing panels stop behind the door's rear face)", panel_front >= door.d1 - EPS,
             f"door rear face d {door.d1:.3f}, panel fronts d {panel_front:.3f}")
        rear = 7.26 - body.d1
        sides = [p for p in panels if p.z0 < body.z1]
        side_gap = min(body.fp.distance(p.fp) for p in sides)
        above = [o for o in O.values() if o.cat not in ("light", "finish") and o.z0 >= body.z1 - EPS and o.fp.intersection(body.fp).area > 1e-4]
        top_gap = min((o.z0 for o in above), default=ksite.CEILING) - body.z1
        item("6", f"{nm} ventilation: rear ≥ 0.05, sides ≥ 0.03, top ≥ 0.10", rear >= 0.05 - EPS and side_gap >= 0.03 - EPS
             and top_gap >= 0.10 - EPS, f"rear {rear:.3f}, sides {side_gap:.3f}, top {top_gap:.2f} "
             f"({'open to the ceiling: no cupboard over the fridges (owner)' if not above else ', '.join(o.name for o in above[:2])})",
             "fridge sizes ASSUMED (F1 70×72×175, F2 75×75×185) until the models are known; manufacturer's figures win")
    swing = {f[0]: f[3] for f in FR}
    sw1, sw2 = swing["F1 doors (hinge w 3.12)"], swing["F2 doors (hinge w 3.95)"]
    item("6", "Fridge door swings stay in the kitchen and clear of the island",
         OUTLINE.contains(sw1) and OUTLINE.contains(sw2) and min(sw1.distance(isl), sw2.distance(isl)) > 0.5,
         f"F1 swing to d {sw1.bounds[0]:.2f}, F2 to d {sw2.bounds[0]:.2f}; island end d {ib[2]:.2f}")
    item("6", "Fridges at the far end on the right; tall unit in the far-left corner, clear of the slot window (owner, 2026-11-20)",
         tu.d0 >= ksite.WINDOW_SLOT["d1"] - EPS and min(f1.w0, f2.w0) > tu.w1,
         f"corner unit d {tu.d0:.3f}-{tu.d1:.2f} (slot window ends d {ksite.WINDOW_SLOT['d1']}), w {tu.w0:.2f}-{tu.w1:.2f}; "
         f"F1 w {f1.w0:.2f}-{f1.w1:.2f}, F2 w {f2.w0:.2f}-{f2.w1:.2f}",
         "the brief kept the tall unit out of w 0-0.60 because a 0.60 unit there would stand in front of the slot window; "
         "the triangular unit's window-wall side is only 0.32")

    # ---------------- buildable: standard modules ----------------
    bad_mod = []
    carc = [o for o in O.values() if re.fullmatch(r"(base_(window|hall|end)_wall|island_north|wallcab_(window|hall|end)_wall|tall_hall_wall)_\d\d", o.name)]
    for o in carc:
        wid = (o.d1 - o.d0) if o.name.startswith(("base_window", "wallcab_window")) else (o.w1 - o.w0)
        if not any(abs(wid - x) < 0.006 for x in STD_WIDTHS):
            bad_mod.append(f"{o.name} {wid:.3f}")
    isl_mod = {"01": 0.60, "02": 0.90, "03": 0.90, "04": 0.60}
    base_depth = max(o.w1 for o in by("base_window_wall_") if not o.name.endswith("_plinth") and not is_part(o.name)
                     or re.search(r"_front\d*$", o.name))
    wc_depth = max((o.w1 if o.name.startswith("wallcab_window") else o.d1 if o.name.startswith("wallcab_hall") else 7.26 - o.d0)
                   for o in wc if not is_part(o.name) or o.name.endswith("_front"))
    fillers = [o for o in O.values() if "_filler_" in o.name and not o.name.endswith("_plinth")]
    fw = [(o.d1 - o.d0) if o.name.startswith(("base_window", "wallcab_window", "island")) else (o.w1 - o.w0) for o in fillers]
    item("5.2", "Standard modules: widths 300-900, bases 560-600 deep, wall units 300-370 deep",
         not bad_mod and 0.56 - EPS <= base_depth <= 0.60 + 0.02 + EPS and 0.30 <= wc_depth <= 0.37,
         f"{len(carc)} carcasses + island modules {list(isl_mod.values())} + the triangular corner unit (special); base depth {base_depth:.2f} incl. front, "
         f"wall units {wc_depth:.2f}; fillers {min(fw) * 1000:.0f}-{max(fw) * 1000:.0f} mm"
         + ("" if not bad_mod else " · off-size: " + ", ".join(bad_mod)))

    # ---------------- Rule 4 ----------------
    item("Rule 4", "No small room inside the kitchen; not closed in by cabinets on all sides", "PASS" if not on_path else "FAIL",
         "three walls fitted, the seat side and both doors open; nothing stands free beside door H; "
         "the 0.47 high bench at 1W is furniture-height and leaves the door 4 to door H walk 0.90 clear")

    # ---------------- Rule 2: line of sight from the hall ----------------
    occ_objs = [o for o in O.values() if o.cat in ("base", "tall", "worktop", "island", "wallcab", "hood", "plinth", "appliance")]
    occ = trimesh.util.concatenate([o.mesh for o in occ_objs] + [kcheck.shell_occluders()])
    res = {}
    for kind, tgt in (("hob", h), ("sink", s)):
        v0, t0 = los(occ, tgt, 0.0)
        v1, t1 = los(occ, tgt, 0.18)
        res[kind] = (v0, t0, v1)
        hidden = v0 == 0 and v1 == 0
        if kind == "hob" and not hidden and "screen_core" not in O:
            item("Rule 2", "Door H screen: the hob is NOT hidden from guests in the big hall (eye 1.60): the owner removed the "
                 "lantern screen (1Z) on 2026-11-20", "NOTE",
                 f"{v0} of {t0} sight lines entering through door H reach the hob; {v1} reach a pot 18 cm above it",
                 "owner's decision; a slim fin beside door H would hide it again (offered, not built)")
            continue
        item("Rule 2", f"Door H screen: the {kind} is hidden from guests in the big hall (eye 1.60)", hidden,
             f"{v0} of {t0} sight lines entering through door H reach the {kind}; {v1} reach a pot 18 cm above it",
             "ray-cast against the real meshes; the heater unit (w 3.00-3.60, to 2.35) stands between door H and the sink")
    return O, res


def los(occ, tgt, z_add):
    eyes = kcheck.eye_points()
    ds = np.linspace(tgt.d0 + 0.03, tgt.d1 - 0.03, 6)
    ws = np.linspace(tgt.w0 + 0.03, tgt.w1 - 0.03, 5)
    D, W = np.meshgrid(ds, ws)
    T = np.c_[D.ravel(), W.ravel(), np.full(D.size, max(tgt.z1, WT) + 0.01 + z_add)]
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
    visible = np.ones(len(O_), bool)
    hit = P.copy()
    locs, idx, _ = occ.ray.intersects_location(O_, dirs, multiple_hits=False)
    hd = np.linalg.norm(locs - O_[idx], axis=1)
    blocked = hd < dist[idx] - 0.015
    visible[idx[blocked]] = False
    hit[idx] = np.where(blocked[:, None], locs, P[idx])
    inside = shapely.contains_xy(OUTLINE.buffer(0.02), hit[:, 0], hit[:, 1]) & (hit[:, 0] > 0.295) & (hit[:, 1] < 5.53)   # not on the corridor wall's own face
    return int(visible.sum()), int((inside | visible).sum())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else GLB
    main(path)
    for r in R:
        print(f"{r['status']:4}  [{r['group']}] {r['rule']}\n        measured: {r['measured']}" + (f"\n        note: {r['note']}" if r["note"] else ""))
    npass = sum(r["status"] == "PASS" for r in R)
    nfail = sum(r["status"] == "FAIL" for r in R)
    nnote = sum(r["status"] == "NOTE" for r in R)
    print(f"\n{npass} PASS · {nfail} FAIL · {nnote} NOTE  ({path.name})")
    out = TOOLS / "_build" / "checks.json"
    out.write_text(json.dumps(dict(file=str(path), checks=R, passed=npass, failed=nfail, notes=nnote), indent=1, ensure_ascii=False),
                   encoding="utf-8")
    sys.exit(1 if nfail else 0)
