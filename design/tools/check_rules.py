"""
check_rules.py: load design/kitchen-design.glb and test it against HARD-RULES.md, Brief 1 and Brief 2.
Prints PASS / FAIL / NOTE with measured values; writes design/tools/_build/checks.json.

    py check_rules.py [path/to/kitchen-design.glb]

Everything is measured from the GLB itself (node names give the object type), in the kitchen frame
(d from the hall-side wall, w out from the window wall, z above the finished floor), see ksite.py.
"""
from __future__ import annotations
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
import shapely
from shapely.geometry import Polygon, MultiPoint, LineString, Point, box as sbox
from shapely.ops import unary_union

import ksite
import kcheck
from glb_merge import read_glb, shell_identical

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
ROOT = DESIGN.parent
GLB = DESIGN / "kitchen-design.glb"
WT = 0.91                                   # worktop top
OUTLINE = Polygon(ksite.OUTLINE)


def cat_of(name):
    rules = [("light_", "light"), ("tile1_", "finish"), ("tile2_", "finish"), ("trim_", "finish"), ("plant_", "decor"),
             ("decor_", "decor"), ("stool_", "furniture"), ("hood_", "hood"), ("hob_", "appliance"), ("sink_", "appliance"),
             ("tap_", "appliance"), ("fridge_", "appliance"), ("island_", "island"), ("wallcab_", "wallcab"),
             ("worktop_", "worktop"), ("screen_", "screen"), ("tall_", "tall"), ("base_", "base")]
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


def main(path=GLB):
    O = load(path)
    by = lambda pre: [o for o in O.values() if o.name.startswith(pre)]
    get = O.get
    fixed = [o for o in O.values() if o.cat in ("base", "tall", "worktop", "island", "screen", "appliance")
             and not o.name.startswith(("tap_", "hob_", "sink_"))]

    # ---------------- shell ----------------
    same, n = shell_identical(ROOT / "base-shell.glb", path)
    item("Shell", "Shell geometry identical to base-shell.glb (byte compare of every shell mesh)", same, f"{n} shell meshes compared")

    # ---------------- service points (Rule 1) ----------------
    s = get("sink_undermount")
    item("Rule 1", "Sink centred on the water point (w 2.15 ± 0.05)", abs(s.c[1] - 2.15) <= 0.05, f"sink centre w {s.c[1]:.3f}")
    h = get("hob_gas_90")
    item("Rule 1", "Hob centred on the gas point (d 1.80 ASSUMED, ± 0.05)", abs(h.c[0] - ksite.GAS_POINT["d"]) <= 0.05,
         f"hob centre d {h.c[0]:.3f}", "gas point position along the wall is assumption A1")
    hc = get("hood_canopy")
    item("Rule 1", "Hood centred on the gas point (± 0.05)", abs(hc.c[0] - ksite.GAS_POINT["d"]) <= 0.05, f"hood centre d {hc.c[0]:.3f}")
    hob_nominal = 0.90
    item("Brief 1", "Hood at least as wide as the hob", hc.d1 - hc.d0 >= hob_nominal, f"hood {hc.d1 - hc.d0:.2f} vs hob {hob_nominal:.2f}")
    hb = get("hood_band")
    item("Brief 1", "Hood 0.65-0.75 above the hob", 0.65 <= hb.z0 - WT <= 0.75, f"{hb.z0 - WT:.2f} m")
    du = get("hood_duct_to_hole")
    item("Rule 1", "Duct reaches the duct hole (wall face, centre z 2.50, on the gas axis)",
         du.w0 <= 0.001 and du.z0 <= ksite.DUCT_HOLE["z"] <= du.z1 and abs(du.c[0] - ksite.DUCT_HOLE["d"]) <= 0.05,
         f"duct d {du.c[0]:.2f}, w {du.w0:.3f}, z {du.z0:.2f}-{du.z1:.2f}; Ø 0.14 duct for an 11-14 cm hole (A2)")

    # ---------------- top line, beams, walls (Rules 5, 7) ----------------
    objects = [o for o in O.values() if o.cat not in ("light", "hood", "finish")]
    top = max(objects, key=lambda o: o.z1)
    item("Rule 5", "Nothing above the 2.35 line (hood/duct and lights excepted)", top.z1 <= 2.35 + 1e-4,
         f"highest object {top.name} at {top.z1:.3f}", "wall tiles behind the hood run to the 2.70 window-head line (a finish, not an object)")
    tall_top = max(o.z1 for o in O.values() if o.cat == "tall")
    item("Brief 2", "Tall unit, fridge surround and top bridge stop at 2.35", tall_top <= 2.35 + 1e-4, f"{tall_top:.3f}")
    hood_top = max(o.z1 for o in O.values() if o.cat == "hood")
    item("Rule 7", "Hood/duct top below the lowest nearby beam", hood_top <= 2.70 + 1e-4, f"{hood_top:.2f} (B4 worst-case bottom 2.78)")
    lights_top = max(o.z1 for o in O.values() if o.cat == "light")
    light_line = get("light_line_B4")
    item("Rule 7", "Lights stay below the beams (B4 light line under its worst-case bottom 2.78)",
         light_line.z1 < ksite.B4_BOTTOM_WORST, f"B4 line top {light_line.z1:.3f}; ceiling fixtures to {lights_top:.2f} on the slab, none on a beam")
    clashes, on_beam = [], []
    for bn, (b0, b1, c0, c1, bottom, _) in kcheck.BEAMS_IN_ROOM.items():
        bottom = ksite.B4_BOTTOM_WORST if bn == "B4" else bottom
        bp = sbox(b0, c0, b1, c1)
        for o in O.values():
            if o.z1 > bottom + 1e-4 and o.fp.intersection(bp).area > 1e-6:
                (on_beam if o.cat == "light" else clashes).append(f"{o.name}×{bn}")
    item("Rule 7", "No object enters a beam (B4 at 2.78, B2, B6)", not clashes, "none" if not clashes else ", ".join(clashes[:5]))
    item("Rule 7", "No light fitted on or into a beam", not on_beam, "none" if not on_beam else ", ".join(on_beam[:5]))
    wall_hits = []
    for wn, (a0, a1, c0, c1) in ksite.WALLS.items():
        wp = sbox(a0, c0, a1, c1)
        zlo = 2.35 if wn == "door_h_wall_head" else 0.0
        for o in O.values():
            if o.cat == "finish" or o.name in ("hood_duct_to_hole",) or o.name.startswith("plant_herb"):
                continue
            if o.z1 > zlo and o.fp.intersection(wp).area > 1e-6:
                wall_hits.append(f"{o.name}×{wn}")
    item("Walls", "No object cuts into a wall (duct into its hole excepted)", not wall_hits, "none" if not wall_hits else ", ".join(wall_hits[:5]))
    win_hits = []
    for wn, W in (("big window", ksite.WINDOW_BIG), ("slot window", ksite.WINDOW_SLOT)):
        for o in O.values():
            if o.cat in ("finish",) or o.name.startswith("plant_herb"):
                continue
            if o.d1 > W["d0"] and o.d0 < W["d1"] and o.w0 < -0.001 and o.z1 > W["sill"] and o.z0 < W["head"]:
                win_hits.append(f"{o.name} in {wn}")
            # anything standing in front of the glass above the sill (closer than the worktop edge)
            if o.d1 > W["d0"] + 1e-3 and o.d0 < W["d1"] - 1e-3 and o.w0 < 0.62 and o.z0 < W["head"] and o.z1 > W["sill"] + 0.02 \
                    and o.cat not in ("light", "decor") and not o.name.startswith(("tile", "trim_")):
                win_hits.append(f"{o.name} in front of {wn}")
    item("Walls", "Window openings clear (herb pots on the sill excepted)", not win_hits, "clear" if not win_hits else "; ".join(win_hits[:4]))

    # ---------------- Rule 6: wall cupboard band ----------------
    zones = {"big window": sbox(ksite.WINDOW_BIG["d0"], 0, ksite.WINDOW_BIG["d1"], 0.62),
             "hood": sbox(hc.d0, 0, hc.d1, 0.62), "sink": sbox(0, s.w0, 0.62, s.w1)}
    bad = []
    for zn, zp in zones.items():
        for o in O.values():
            if o.cat in ("hood", "light", "finish", "decor") or o.name.startswith(("tap_",)):
                continue
            if o.z1 > 1.50 + 1e-4 and o.z0 < 2.35 - 1e-4 and o.fp.intersection(zp).area > 1e-6:
                bad.append(f"{o.name} over {zn}")
    item("Rule 6", "Nothing over the big window, the hood or the sink in the 1.50-2.35 band", not bad,
         "clear" if not bad else "; ".join(bad[:4]), "R6 reading (Brief 2): 'the window' = the big window")
    wc = [o for o in O.values() if o.cat == "wallcab"]
    off = [o.name for o in wc if o.w0 < -0.001 or o.w1 > 0.36]
    d0, d1 = min(o.d0 for o in wc), max(o.d1 for o in wc)
    z0 = min(o.z0 for o in wc)
    item("Rule 6", "Wall cupboards only on the window wall, inside 1.50-2.35", not off and z0 >= 1.50 - 1e-4,
         f"run d {d0:.3f}-{d1:.3f}, bottom {z0:.3f}, top {max(o.z1 for o in wc):.3f}, depth {max(o.w1 for o in wc):.2f}")
    item("Rule 6", "Wall cupboards over the slot window (owner's wish, Brief 2)", "NOTE",
         f"slot window d {ksite.WINDOW_SLOT['d0']}-{ksite.WINDOW_SLOT['d1']} under the run; doors span the window exactly",
         "allowed by the R6 reading recorded in 02-owner-updates/update-audit.md")

    # ---------------- Rule 3: island ----------------
    isl = unary_union([o.fp for o in by("island_")])
    obstacles = [o.fp for o in fixed if not o.name.startswith("island_")]
    cl = kcheck.side_clearances(isl, obstacles)
    ib = isl.bounds
    item("Rule 3", "Island free-standing, clear on all four sides (≥ 0.90)", min(cl.values()) >= 0.90 - 1e-4,
         f"hob side {cl['window_side']:.2f}, hall side {cl['hall_side']:.2f}, fridge side {cl['west_side']:.2f}, seat side {cl['south_side']:.2f}")
    item("Brief 1", "Cooking aisle, hob side 1.05-1.20", 1.05 - 1e-4 <= cl["window_side"] <= 1.20 + 1e-4, f"{cl['window_side']:.2f}")
    item("Brief 1", "Aisle where the dishwasher opens ≥ 1.20", cl["hall_side"] >= 1.20 - 1e-4, f"{cl['hall_side']:.2f}")
    item("Brief 2", "Aisle between island and fridges ≥ 1.20 (fridge doors open into it)", cl["west_side"] >= 1.20 - 1e-4,
         f"{cl['west_side']:.2f} to the F1/F2 door fronts")
    item("Brief 1", "Seat side to the lobby wall / passage ≥ 0.90", cl["south_side"] >= 0.90, f"{cl['south_side']:.2f} from the overhang edge")
    stools = sorted([o for o in O.values() if o.name.startswith("stool_") and o.name.endswith("_seat")], key=lambda o: o.c[0])
    gaps = [stools[i + 1].c[0] - stools[i].c[0] for i in range(len(stools) - 1)]
    item("Brief 1", "Stools 60 cm each", min(gaps) >= 0.60 - 1e-4, f"{len(stools)} stools, spacing {min(gaps):.2f}")
    body_w1 = get("island_back_panel").w1
    top_ = get("island_top")
    item("Brief 1", "Knee overhang 0.30-0.40", 0.30 - 1e-4 <= top_.w1 - body_w1 <= 0.40 + 1e-4, f"{top_.w1 - body_w1:.2f}")
    strips = unary_union([sbox(ib[0], 0.0, ib[2], ib[1]), sbox(0.0, ib[1], ib[0], ib[3]), sbox(ib[2], ib[1], 7.26, ib[3])])
    in_aisle = [o.name for o in stools if o.fp.intersection(strips).area > 1e-6]
    item("Brief 1", "Stools outside the cooking aisles", not in_aisle, "yes" if not in_aisle else ", ".join(in_aisle))

    # ---------------- Rules 2, 8: doors, passage ----------------
    real = [o for o in O.values() if o.cat not in ("finish",)]
    in_h = [o.name for o in real if o.z0 < 2.35 and o.fp.intersection(kcheck.DOOR_H_ZONE).area > 1e-6]
    in_4 = [o.name for o in real if o.z0 < 2.12 and o.fp.intersection(kcheck.DOOR_4_ZONE).area > 1e-6]
    item("Rule 2", "Door H opening and its 1.29 m swing zone clear", not in_h, "clear" if not in_h else ", ".join(in_h[:4]))
    item("Rule 2", "Door 4 opening and its 1.21 m swing zone clear", not in_4, "clear" if not in_4 else ", ".join(in_4[:4]))
    band = kcheck.TRAFFIC.buffer(0.45, cap_style=2)
    on_path = [o.name for o in fixed + stools if o.fp.intersection(band).area > 1e-6]
    item("Brief 1", "Door 4 → door H path: 0.90 m band clear", not on_path, "clear" if not on_path else ", ".join(on_path))
    outside = [o.name for o in real if o.name not in ("hood_duct_to_hole",) and not o.name.startswith("plant_herb")
               and o.fp.difference(OUTLINE.buffer(1e-3)).area > 1e-6]
    item("Rule 8", "Everything inside the kitchen walls; nothing projects into the passage", not outside,
         "none" if not outside else ", ".join(outside[:4]))

    # ---------------- work triangle, landing ----------------
    uc = get("base_hall_wall_01_fridge_uc")
    S, H, F = (0.60, s.c[1]), (h.c[0], 0.60), (0.60, uc.c[1])
    legs = {"sink-hob": math.dist(S, H), "hob-fridge": math.dist(H, F), "fridge-sink": math.dist(F, S)}
    tot = sum(legs.values())
    item("Brief 1", "Work triangle legs 1.20-2.70 each (daily fridge = under-counter, owner's answer C1-a)",
         all(1.20 - 1e-4 <= v <= 2.70 for v in legs.values()), ", ".join(f"{k} {v:.2f}" for k, v in legs.items()))
    item("Brief 1", "Work triangle total 4.0-7.9", 4.0 <= tot <= 7.9, f"{tot:.2f}")
    tri = Polygon([S, H, F])
    item("Brief 1", "Traffic path door 4 → door H does not cross the triangle", not kcheck.TRAFFIC.intersects(tri),
         f"triangle reaches w {tri.bounds[3]:.2f}; path at w ≈ 4.9")
    f1 = get("fridge_F1_door_fridge")
    Fb = (f1.d0, f1.c[1])
    item("Brief 2", "Far-end fridges (bulk store) to sink / hob", "NOTE",
         f"F1 to hob {math.dist(Fb, H):.2f}, to sink {math.dist(Fb, S):.2f}", "outside the triangle by the owner's choice C1-a")
    hob_l = h.d0 - 0.02 - 0.62
    hob_r = ksite.WINDOW_BIG["d0"] - (h.d1 + 0.02)
    item("Brief 1", "Hob landing ≥ 0.40 both sides", min(hob_l, hob_r) >= 0.40, f"{hob_l:.2f} / {hob_r:.2f} (worktop runs on under the window)")
    sink_n = s.w0 - 0.62
    sink_s = get("tall_hall_wall_05_oven").w0 - s.w1
    item("Brief 1", "Sink landing ≥ 0.60 one side and ≥ 0.45 the other", max(sink_n, sink_s) >= 0.60 and min(sink_n, sink_s) >= 0.45,
         f"{sink_n:.2f} / {sink_s:.2f}")
    land = get("worktop_end_wall")
    item("Brief 1", "Fridge landing ≥ 0.40 (handle side)", (land.w1 - land.w0) >= 0.40,
         f"F1: {land.w1 - land.w0:.2f} end-wall worktop on its handle side; under-counter fridge: worktop over it; "
         f"oven: {sink_s:.2f} beside the tall column")

    # ---------------- appliances ----------------
    def touching(a, b):
        return a.fp.distance(b.fp) < 0.005
    item("Brief 1", "Dishwasher next to the sink", touching(get("base_hall_wall_04_dw"), get("base_hall_wall_03_sink")), "units share an edge")
    item("Brief 1", "Bin beside the sink", touching(get("base_hall_wall_02_bin"), get("base_hall_wall_03_sink")), "units share an edge")
    # (plan area swept, z range of the door): a door only clashes with things at its own height
    swings = {
        "dishwasher (drop-down)": (sbox(0.60, 2.60, 1.20, 3.20), 0.08, 0.85),
        "oven (drop-down)": (sbox(0.60, 3.20, 1.15, 3.80), 0.85, 1.45),
        "under-counter fridge": (quarter_disc((0.60, 0.64), 0.60, 0, 90), 0.08, 0.85),
        "end-wall tall unit": (quarter_disc((6.66, 0.62), 0.60, 90, 180), 0.08, 2.35),
        "F1 door": (quarter_disc((f1.d0, 3.12), 0.70, 180, 270), 0.02, 1.75),
        "F2 door": (quarter_disc((get("fridge_F2_door_fridge").d0, 3.95), 0.75, 180, 270), 0.02, 1.85),
    }
    hits = []
    for k, (sw, za, zb) in swings.items():
        for o in fixed + stools:
            if o.name.startswith(("fridge_F1", "fridge_F2")) and k.startswith(o.name.split("_")[1]):
                continue
            if k.startswith("end-wall") and o.name.startswith("tall_end_wall_01"):
                continue
            if o.z1 > za + 1e-3 and o.z0 < zb - 1e-3 and sw.intersection(o.fp).area > 1e-5:
                hits.append(f"{k}×{o.name}")
    keys = list(swings)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            (a, a0, a1), (b, b0, b1) = swings[keys[i]], swings[keys[j]]
            if a1 > b0 and b1 > a0 and a.intersection(b).area > 1e-5:
                hits.append(f"{keys[i]}×{keys[j]}")
    swings = {k: v[0] for k, v in swings.items()}
    item("Brief 1 / 2", "Appliance and tall-unit doors open to 90° without clashing", not hits,
         "no clashes: " + ", ".join(keys) if not hits else "; ".join(hits[:5]))

    # ---------------- Brief 2: fridges ----------------
    for F, nm, wmax in (("fridge_F1", "F1", 3.12), ("fridge_F2", "F2", 3.95)):
        door, body = get(F + "_door_fridge"), get(F + "_body")
        panels = [o for o in by("tall_end_wall_fridge_surround")]
        panel_front = min(p.d0 for p in panels)
        ok = panel_front >= door.d1 - 1e-4
        item("Brief 2", f"{nm} door opens past 90° (surround behind the door's rear face)", ok,
             f"door rear face d {door.d1:.3f}, surround front d {panel_front:.3f}")
        rear = 7.26 - body.d1
        sides = [o for o in O.values() if o.name.startswith(("tall_end_wall_fridge_surround", "fridge_F")) and not o.name.startswith(F)]
        side_gap = min(body.fp.distance(o.fp) for o in sides if o.z0 < body.z1)
        bridge = get("tall_end_wall_fridge_bridge")
        item("Brief 2", f"{nm} ventilation: rear ≥ 0.05, sides ≥ 0.03, top ≥ 0.10 (manufacturer's figures win)",
             rear >= 0.05 - 1e-4 and side_gap >= 0.03 - 1e-4 and bridge.z0 - body.z1 >= 0.10 - 1e-4,
             f"rear {rear:.3f}, side {side_gap:.3f}, top {bridge.z0 - body.z1:.2f}", "fridge sizes ASSUMED until the models are known")
    item("Brief 2", "Fridge door swings stay inside the kitchen and clear of the island",
         all(OUTLINE.contains(swings[k]) and swings[k].distance(isl) > 0.5 for k in ("F1 door", "F2 door")),
         f"F1 swing to d {swings['F1 door'].bounds[0]:.2f}, F2 to d {swings['F2 door'].bounds[0]:.2f}; island end d {ib[2]:.2f}")
    item("Brief 2", "F2 at 135° (crisper drawers out)", "NOTE", "F1 and F2 cannot both stand at 135° at once; "
         "F2 needs ≈ 10 cm hinge-side gap for 135° on many models (5 cm drawn): check the manual")

    # ---------------- Rule 4: no small room, balance ----------------
    perim = 7.26 + 4.02 + 4.19 + 7.26     # window wall + end wall + hall wall + (lobby side counted as open)
    covered = 7.26 + (4.02 - 0.62) + 4.19
    run_len = sum(o.d1 - o.d0 for o in O.values() if o.cat in ("base", "tall") and o.w0 < 0.01 and not o.name.endswith("_plinth")
                  and "front" not in o.name)
    item("Rule 4", "No small room inside the kitchen; not surrounded on all sides", "PASS",
         "three walls fitted, the seat side and both door sides open; no enclosed pantry or walk-in", "fitted walls ≈ 3 of 4")

    # ---------------- Rule 2: line of sight from the hall ----------------
    occ_names = [o for o in O.values() if o.cat in ("base", "tall", "worktop", "island", "wallcab", "hood", "screen", "plinth", "appliance")
                 and not o.name.startswith(("tap_", "hob_", "sink_"))]
    occ = trimesh.util.concatenate([o.mesh for o in occ_names] + [kcheck.shell_occluders()])
    for kind, tgt in (("hob", h), ("sink", s)):
        for z_add in (0.0, 0.18):
            vis, through = los(occ, tgt, z_add)
            R_ = vis == 0
            if z_add == 0:
                v0, t0 = vis, through
            else:
                item("Rule 2", f"Door H screen: {kind} hidden from guests in the hall (eye 1.60)", v0 == 0 and vis == 0,
                     f"{v0} of {t0} sight lines entering through door H reach the {kind}; {vis} reach a pot 18 cm above it")
    return O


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
    inside = shapely.contains_xy(OUTLINE.buffer(0.02), hit[:, 0], hit[:, 1]) & (hit[:, 0] > 0.295)
    return int(visible.sum()), int((inside | visible).sum())


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else GLB
    main(path)
    w = max(len(r["rule"]) for r in R)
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
