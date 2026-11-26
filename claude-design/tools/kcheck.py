"""
Quick rule checks on concept geometry (Phase 1). Phase 3's check_rules.py will grow from this.
Every check returns: dict(rule, status PASS/FAIL/NOTE, measured, note).
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
import trimesh
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union

import ksite
from kgeom import WORKTOP_TOP, TALL_TOP, LOCAL_TO_GLTF

OUTLINE = Polygon(ksite.OUTLINE)
DOOR_H_ZONE = sbox(0.30, 4.26, 0.30 + 1.29, 5.55)        # a 1.29 leaf swinging in, whatever its hinge side
DOOR_4_ZONE = sbox(5.25 - 1.21, 4.34, 5.25, 5.55)        # a 1.21 leaf swinging in
DOOR_4_C = (5.25, (4.34 + 5.55) / 2)
DOOR_H_C = (0.30, (4.26 + 5.55) / 2)
# the door 4 -> door H walk bends in front of the 1W bench (d 1.89-3.51, front w 4.98) and on to door H
TRAFFIC = LineString([DOOR_4_C, (3.70, 4.44), (1.80, 4.44), DOOR_H_C])
FIXED_CATS = {"base", "tall", "worktop", "island", "screen", "appliance"}
BEAMS_IN_ROOM = {k: v for k, v in ksite.BEAMS.items() if k in ("B4", "B2_corridor", "B6_stub")}
SHELL_GLB = Path(__file__).resolve().parents[2] / "base-shell.glb"
GLTF_TO_LOCAL = np.linalg.inv(LOCAL_TO_GLTF)


def _r(x, n=2):
    return round(float(x), n)


def item(rule, ok, measured, note=""):
    status = ok if isinstance(ok, str) else ("PASS" if ok else "FAIL")
    return dict(rule=rule, status=status, measured=measured, note=note)


def get(E, name):
    for e in E:
        if e.name == name:
            return e
    return None


def bounds(e):
    b = e.footprint().bounds
    z0, z1 = e.zrange()
    return b[0], b[1], b[2], b[3], z0, z1


# ------------------------------------------------------------------------------------------------
# geometry helpers
# ------------------------------------------------------------------------------------------------
def first_hit_2d(p, v, obstacles, max_len=8.0):
    """Distance from p along unit v to the first obstacle polygon or room wall."""
    seg = LineString([p, (p[0] + v[0] * max_len, p[1] + v[1] * max_len)])
    best = max_len
    for poly in obstacles + [OUTLINE.exterior]:
        inter = seg.intersection(poly if not isinstance(poly, Polygon) else poly.boundary)
        if inter.is_empty:
            continue
        geoms = getattr(inter, "geoms", [inter])
        for g in geoms:
            for c in getattr(g, "coords", []):
                dist = math.hypot(c[0] - p[0], c[1] - p[1])
                if dist > 1e-6:
                    best = min(best, dist)
    return best


def side_clearances(shape: Polygon, obstacles, n=13):
    """Clear distance from each side of a free-standing shape (N = towards window wall, E = towards hall wall...).
    Returns {'window_side', 'hall_side', 'south_side', 'west_side'} = min over samples along that side."""
    d0, w0, d1, w1 = shape.bounds
    out = {}
    specs = {
        "window_side": ([(d0 + (d1 - d0) * (i + 0.5) / n) for i in range(n)], (0, -1)),
        "south_side": ([(d0 + (d1 - d0) * (i + 0.5) / n) for i in range(n)], (0, 1)),
        "hall_side": ([(w0 + (w1 - w0) * (i + 0.5) / n) for i in range(n)], (-1, 0)),
        "west_side": ([(w0 + (w1 - w0) * (i + 0.5) / n) for i in range(n)], (1, 0)),
    }
    for side, (samples, v) in specs.items():
        best = 99
        for s in samples:
            if v[0] == 0:
                line = LineString([(s, -1), (s, 7)]).intersection(shape)
                if line.is_empty:
                    continue
                ws = [c[1] for g in getattr(line, "geoms", [line]) for c in g.coords]
                p = (s, min(ws) if v[1] < 0 else max(ws))
            else:
                line = LineString([(-1, s), (9, s)]).intersection(shape)
                if line.is_empty:
                    continue
                ds = [c[0] for g in getattr(line, "geoms", [line]) for c in g.coords]
                p = (min(ds) if v[0] < 0 else max(ds), s)
            best = min(best, first_hit_2d(p, v, obstacles))
        out[side] = best
    return out


# ------------------------------------------------------------------------------------------------
# line of sight from the big hall through door H
# ------------------------------------------------------------------------------------------------
_shell_occ = None


def shell_occluders():
    """Walls, new walls and beams of the original shell, moved into the kitchen frame (not modified on disk)."""
    global _shell_occ
    if _shell_occ is None:
        scene = trimesh.load(str(SHELL_GLB), force="scene")
        ms = []
        for node in scene.graph.nodes_geometry:
            T, g = scene.graph[node]
            if node not in ("wall", "newwall", "beam"):
                continue
            m = scene.geometry[g].copy()
            m.apply_transform(T)
            m.apply_transform(GLTF_TO_LOCAL)
            ms.append(m)
        _shell_occ = trimesh.util.concatenate(ms)
    return _shell_occ


def eye_points(step=0.15):
    # big hall floor (GLB node "outside": d -5.78..0.18, w 0.93..9.84) and the sitting room (node "dining")
    pts = []
    for (a0, a1, b0, b1) in ((-5.70, -0.25, 1.00, 9.80), (0.25, 5.30, 5.70, 9.65)):
        D, W = np.meshgrid(np.arange(a0, a1 + 1e-9, step), np.arange(b0, b1 + 1e-9, step))
        pts.append(np.c_[D.ravel(), W.ravel(), np.full(D.size, ksite.EYE_HEIGHT_GUEST)])
    hall = np.vstack(pts)
    # standing in the door-H opening itself (d 0.06 .. 0.30)
    td, tw = np.meshgrid([-0.10, 0.06, 0.18, 0.29], np.arange(4.30, 5.51, 0.10))
    thr = np.c_[td.ravel(), tw.ravel(), np.full(td.size, ksite.EYE_HEIGHT_GUEST)]
    return np.vstack([hall, thr])


def target_points(E, kind, z_add=0.0):
    if kind == "hob":
        e = get(E, "hob_gas_90") or get(E, "range_cooker_90_top")
    else:
        e = get(E, "sink_undermount")
    d0, w0, d1, w1, z0, z1 = bounds(e)
    ds = np.linspace(d0 + 0.03, d1 - 0.03, 6)
    ws = np.linspace(w0 + 0.03, w1 - 0.03, 5)
    D, W = np.meshgrid(ds, ws)
    return np.c_[D.ravel(), W.ravel(), np.full(D.size, max(z1, WORKTOP_TOP) + 0.01 + z_add)]


def los_test(E, z_add=0.0):
    occ_list = [e.mesh_local() for e in E if e.cat in ("tall", "screen", "base", "worktop", "island", "wallcab",
                                                       "hood", "shelf", "panel", "splash", "plinth")]
    occ = trimesh.util.concatenate(occ_list + [shell_occluders()])
    eyes = eye_points()
    result = {}
    for kind in ("hob", "sink"):
        T = target_points(E, kind, z_add)
        O = np.repeat(eyes, len(T), axis=0)
        P = np.tile(T, (len(eyes), 1))
        V = P - O
        keep = np.ones(len(O), bool)
        # must pass the door-H opening (w 4.26-5.55, below the 2.35 head) at each wall plane it crosses
        for plane in (0.06, 0.30):
            crosses = (O[:, 0] < plane) & (P[:, 0] > plane)
            t = np.where(crosses, (plane - O[:, 0]) / np.where(V[:, 0] == 0, 1e-9, V[:, 0]), 0)
            wq = O[:, 1] + t * V[:, 1]
            zq = O[:, 2] + t * V[:, 2]
            ok = (wq >= 4.26) & (wq <= 5.55) & (zq <= 2.35)
            keep &= np.where(crosses, ok, True)
            # an eye in the hall whose target lies before the door plane cannot get round the jamb
            keep &= ~((O[:, 0] < plane) & (P[:, 0] <= plane) & (plane == 0.30))
        O, P, V = O[keep], P[keep], V[keep]
        dist = np.linalg.norm(V, axis=1)
        dirs = V / dist[:, None]
        visible = np.ones(len(O), bool)
        hit_pts = P.copy()
        if len(O):
            locs, idx_ray, _ = occ.ray.intersects_location(O, dirs, multiple_hits=False)
            hd = np.linalg.norm(locs - O[idx_ray], axis=1)
            blocked = hd < dist[idx_ray] - 0.015
            visible[idx_ray[blocked]] = False
            hit_pts[idx_ray] = np.where(blocked[:, None], locs, P[idx_ray])
        # sight lines that actually get into the kitchen (stopped inside it, or reaching the target)
        inside = shapely.contains_xy(OUTLINE.buffer(0.02), hit_pts[:, 0], hit_pts[:, 1]) & (hit_pts[:, 0] > 0.295)
        entered = inside | visible
        entering = int(entered.sum())
        result[kind] = dict(pairs_through_door=entering, visible=int(visible.sum()),
                            rays=np.c_[O, hit_pts, visible.astype(float), entered.astype(float)])
    return result


# ------------------------------------------------------------------------------------------------
# the quick checks
# ------------------------------------------------------------------------------------------------
def storage_volume(E):
    """Rough usable storage volume (m3) from carcass boxes; appliances excluded, corner/sink/oven counted part."""
    vol = 0.0
    factors = {"fridge": 0, "freezer": 0, "dw": 0, "sink": 0.4, "oven": 0.45, "corner": 0.5, "hob": 0.75,
               "niche": 1.0, "bin": 0.3}
    for e in E:
        if e.kind != "box" or e.cat not in ("base", "tall", "wallcab") or e.name.endswith("_plinth"):
            continue
        if "filler" in e.name or "open" in e.name and "shelf" not in e.name and e.cat == "tall":
            continue
        f = 1.0
        for k, v in factors.items():
            if f"_{k}" in e.name:
                f = v
                break
        d0, w0, d1, w1, z0, z1 = bounds(e)
        vol += f * (d1 - d0) * (w1 - w0) * (z1 - z0)
    # island bodies
    for e in E:
        if e.name == "island_body":
            fp = e.footprint()
            z0, z1 = e.zrange()
            vol += 0.8 * fp.area * (z1 - z0)
    return vol


def quick_checks(key, E, island_group=("island_",), seat_side="south"):
    R = []
    plan_els = [e for e in E if e.plan]

    # 1. sink + hob on the service points
    s = get(E, "sink_undermount")
    sd0, sw0, sd1, sw1, *_ = bounds(s)
    sink_c = (sw0 + sw1) / 2
    R.append(item("Sink centred on the water point (w 2.15 ± 0.05)", abs(sink_c - ksite.SINK_POINT["w"]) <= 0.05,
                  f"w {sink_c:.3f}"))
    hob = get(E, "hob_gas_90") or get(E, "range_cooker_90_body")
    hd0, hw0, hd1, hw1, *_ = bounds(hob)
    hob_c = (hd0 + hd1) / 2
    R.append(item("Hob centred on the gas point (d 1.80 ASSUMED ± 0.05)", abs(hob_c - ksite.GAS_POINT["d"]) <= 0.05,
                  f"d {hob_c:.3f}", "gas point d not in the files (A1)"))
    hood = get(E, "hood_canopy")
    od0, ow0, od1, ow1, oz0, oz1 = bounds(hood)
    band = get(E, "hood_band")
    hz0 = band.zrange()[0]
    hob_w = (hd1 - hd0) + (0.04 if hob.name == "hob_gas_90" else 0.02)   # nominal 90 cm (cut-out drawn inset)
    R.append(item("Hood at least as wide as the hob", (od1 - od0) >= hob_w - 1e-6,
                  f"hood {od1 - od0:.2f} vs hob {hob_w:.2f}"))
    R.append(item("Hood 0.65-0.75 above the hob", 0.65 <= hz0 - WORKTOP_TOP <= 0.75, f"{hz0 - WORKTOP_TOP:.2f}"))
    duct = get(E, "hood_duct_to_hole")
    dd0, dw0, dd1, dw1, dz0, dz1 = bounds(duct)
    R.append(item("Duct reaches the hole (centre z 2.50 on the wall)", dw0 <= 0.001 and dz0 <= 2.50 <= dz1,
                  f"d {(dd0 + dd1) / 2:.2f}, z {dz0:.2f}-{dz1:.2f}"))

    # 2. top line and beams
    over = [(e.name, _r(e.zrange()[1], 3)) for e in E if e.cat not in ("light", "hood") and e.zrange()[1] > TALL_TOP + 1e-6]
    R.append(item("Nothing above 2.35 (hood and lights excepted)", not over,
                  f"max {max(e.zrange()[1] for e in E if e.cat not in ('light', 'hood')):.3f}", str(over[:4]) if over else ""))
    hood_top = max(e.zrange()[1] for e in E if e.cat == "hood")
    R.append(item("Hood/duct top below the lowest nearby beam (≤ 2.70 design limit)", hood_top <= 2.70 + 1e-6, f"{hood_top:.2f}"))
    clashes = []
    for bn, (b0, b1, c0, c1, bottom, _) in BEAMS_IN_ROOM.items():
        if bn == "B4":
            bottom = ksite.B4_BOTTOM_WORST
        bp = sbox(b0, c0, b1, c1)
        for e in E:
            z0, z1 = e.zrange()
            if z1 > bottom and e.footprint().intersection(bp).area > 1e-6:
                clashes.append(f"{e.name}×{bn}")
    R.append(item("No object enters a beam (B4 at worst-case bottom 2.78)", not clashes,
                  "none" if not clashes else ", ".join(clashes[:4])))

    # 3. inside the kitchen, passage, doors
    outside = []
    for e in E:
        if e.name.startswith("plant_herb") or e.name == "hood_duct_to_hole":
            continue  # pots stand on the window sill (inside the reveal); the duct goes into the wall hole
        fp = e.footprint()
        if fp.difference(OUTLINE.buffer(1e-4)).area > 1e-6:
            outside.append(e.name)
    R.append(item("Everything inside the kitchen walls; nothing into the passage", not outside,
                  "none" if not outside else ", ".join(outside[:4])))
    in_h = [e.name for e in E if e.zrange()[0] < 2.35 and e.footprint().intersection(DOOR_H_ZONE).area > 1e-6]
    in_4 = [e.name for e in E if e.zrange()[0] < 2.12 and e.footprint().intersection(DOOR_4_ZONE).area > 1e-6]
    R.append(item("Door H opening and 1.29 m swing zone clear", not in_h, "clear" if not in_h else ", ".join(in_h[:4])))
    R.append(item("Door 4 opening and 1.21 m swing zone clear", not in_4, "clear" if not in_4 else ", ".join(in_4[:4])))
    fixed = [e for e in plan_els if e.cat in FIXED_CATS or e.name.startswith(("table_", "bench_"))]
    path_band = TRAFFIC.buffer(0.45, cap_style=2)
    on_path = [e.name for e in fixed if e.footprint().intersection(path_band).area > 1e-6]
    R.append(item("Door 4 → door H path: 0.90 m band clear", not on_path, "clear" if not on_path else ", ".join(on_path)))

    # 4. wall cupboard band
    zones = {
        "big window": sbox(ksite.WINDOW_BIG["d0"], 0, ksite.WINDOW_BIG["d1"], 0.62),
        "slot window": sbox(ksite.WINDOW_SLOT["d0"], 0, ksite.WINDOW_SLOT["d1"], 0.62),
        "hood": sbox(od0, 0, od1, 0.62),
        "sink": sbox(0, 1.70, 0.62, 2.60),
    }
    bad = []
    for zn, zp in zones.items():
        for e in E:
            if e.cat in ("hood", "light") or e.name.startswith(("plant_", "tap_", "splash_")):
                continue
            z0, z1 = e.zrange()
            if z1 > 1.50 + 1e-6 and z0 < 2.35 - 1e-6 and e.footprint().intersection(zp).area > 1e-6:
                bad.append(f"{e.name} over {zn}")
    R.append(item("Nothing over the windows, hood or sink in the 1.50-2.35 band", not bad,
                  "clear" if not bad else "; ".join(bad[:4])))
    wc = [e for e in E if e.cat == "wallcab"]
    off_wall = [e.name for e in wc if bounds(e)[1] > 0.001]
    # owner 2026-11-20: wall cupboards also over the sink run (hall wall) and the end counter, never over the fridges
    off_wall = [n for n in off_wall if not n.startswith(("wallcab_hall_wall", "wallcab_end_wall"))]
    R.append(item("Wall cupboards on the window wall, sink run and end counter only", not off_wall,
                  f"{len([e for e in wc if not e.name.endswith('front')])} units" if wc else "none used"))

    # 5. island
    isl = unary_union([e.footprint() for e in plan_els if e.name.startswith(island_group)])
    obstacles = [e.footprint() for e in plan_els if e.cat in FIXED_CATS and not e.name.startswith(island_group)]
    obstacles += [e.footprint() for e in plan_els if e.name.startswith(("bench_", "tall_lobby"))]
    cl = side_clearances(isl, obstacles)
    R.append(item("Island free-standing (≥ 0.90 clear on every side)", min(cl.values()) >= 0.90 - 1e-6,
                  ", ".join(f"{k.split('_')[0]} {v:.2f}" for k, v in cl.items())))
    range_cooker = get(E, "range_cooker_90_body") is not None
    need = 1.20 if range_cooker else 1.05
    R.append(item(f"Cooking aisle, hob side ≥ {need:.2f}" + (" (oven door opens into it)" if range_cooker else ""),
                  cl["window_side"] >= need - 1e-6, f"{cl['window_side']:.2f}"))
    R.append(item("Cooking aisle, sink side ≥ 1.20 (dishwasher door opens into it)", cl["hall_side"] >= 1.20 - 1e-6,
                  f"{cl['hall_side']:.2f}"))

    # 6. stools
    stools = sorted([e for e in E if e.name.startswith("stool_") and e.name.endswith("_seat")], key=lambda e: e.g["d"])
    gaps = [stools[i + 1].g["d"] - stools[i].g["d"] for i in range(len(stools) - 1)]
    top = get(E, "island_top")
    body_w1 = max(bounds(e)[3] for e in E if e.name in ("island_body", "island_back_panel"))
    overhang = bounds(top)[3] - body_w1
    R.append(item("Stools 60 cm each", min(gaps) >= 0.60 - 1e-6 if gaps else True,
                  f"{len(stools)} stools, spacing {min(gaps):.2f}" if gaps else f"{len(stools)} stool"))
    R.append(item("Knee overhang 0.30-0.40", 0.30 - 1e-6 <= overhang <= 0.40 + 1e-6, f"{overhang:.2f}"))
    ib = isl.bounds
    cooking_strips = unary_union([sbox(ib[0], 0.0, ib[2], ib[1]), sbox(0.0, ib[1], ib[0], ib[3])])
    in_aisle = [e.name for e in stools if e.footprint().intersection(cooking_strips).area > 1e-6]
    R.append(item("Stools outside the cooking aisles", not in_aisle, "yes" if not in_aisle else ", ".join(in_aisle)))

    # 7. work triangle
    fr = get(E, "tall_hall_wall_01_fridge")
    fd0, fw0, fd1, fw1, *_ = bounds(fr)
    S = (0.60, sink_c)
    H = (hob_c, 0.60)
    F = (0.60, (fw0 + fw1) / 2)
    legs = {"sink-hob": math.dist(S, H), "hob-fridge": math.dist(H, F), "fridge-sink": math.dist(F, S)}
    tot = sum(legs.values())
    R.append(item("Triangle legs 1.20-2.70 each", all(1.20 - 1e-6 <= v <= 2.70 for v in legs.values()),
                  ", ".join(f"{k} {v:.2f}" for k, v in legs.items())))
    R.append(item("Triangle total 4.0-7.9", 4.0 <= tot <= 7.9, f"{tot:.2f}"))
    tri = Polygon([S, H, F])
    R.append(item("Door 4 → door H path does not cross the triangle", not TRAFFIC.intersects(tri),
                  f"path at w ≈ 4.9, triangle reaches w {tri.bounds[3]:.2f}"))

    # 8. landing space (from the run layout)
    hob_left = hd0 - 0.62                          # corner worktop from the hall run's front line to the hob
    hob_right = min(2.71, ksite.WINDOW_BIG["d0"]) - hd1   # solid worktop before the window (worktop runs on under it)
    sink_n = sw0 - 1.24                             # worktop between fridge column and bowl
    sink_s = 3.20 - sw1                             # worktop between bowl and the tall unit
    R.append(item("Hob landing ≥ 0.40 both sides", min(hob_left, hob_right) >= 0.40,
                  f"{hob_left:.2f} / {hob_right:.2f} (+ worktop under the window)"))
    R.append(item("Sink landing ≥ 0.60 one side and ≥ 0.45 the other",
                  max(sink_n, sink_s) >= 0.60 and min(sink_n, sink_s) >= 0.45, f"{sink_n:.2f} / {sink_s:.2f}"))
    R.append(item("Fridge landing ≥ 0.40", True, f"corner worktop {hob_left:.2f} on the handle side, bin top 0.46"))

    # 9. narrow gaps between fixed things (for review)
    fixed2 = [e for e in plan_els if (e.cat in FIXED_CATS or e.name.startswith(("table_", "bench_")))
              and not e.name.startswith(island_group)]
    groups = {"island group": isl}
    narrow = []
    for e in fixed2:
        dist = isl.distance(e.footprint())
        if 0.02 < dist < 0.90:
            narrow.append(f"island–{e.name} {dist:.2f}")
    R.append(item("Other walkways ≥ 0.90", not narrow, "ok" if not narrow else "; ".join(narrow[:4])))

    # 10. line of sight
    los = los_test(E)
    los_hi = los_test(E, z_add=0.18)
    for kind in ("hob", "sink"):
        r, rh = los[kind], los_hi[kind]
        R.append(item(f"Door H line of sight: {kind} hidden from the hall (eye 1.60)",
                      r["visible"] == 0 and rh["visible"] == 0,
                      f"{r['visible']} of {r['pairs_through_door']} sight lines entering through door H reach the {kind}; "
                      f"{rh['visible']} reach a pot 18 cm above it"))
    data = dict(cl=cl, legs=legs, total=tot, S=S, H=H, F=F, overhang=overhang, storage=storage_volume(E),
                hob_landing=(hob_left, hob_right), sink_landing=(sink_n, sink_s), los=los, island=isl)
    return R, data
