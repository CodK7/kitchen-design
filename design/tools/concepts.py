"""
Phase 1: three concepts as named 3D elements in the kitchen frame (d, w, z).
Run build_concepts.py to export GLB, plans, palettes and quick checks.

Shared, fixed by the site (identical in all three):
  - hob/range centred on the gas point (ASSUMPTION A1: d = 1.80) with the hood above it
  - sink centred on the water point (hall wall, w 2.15), wall-mounted mixer on the 1.12 m supplies
  - fridge column at the elbow of the L (hall wall w 0.65-1.25): the only full-height fridge
    position where every work-triangle leg is 1.20-2.70 m
  - a tall element + screen at the north end of the hall run, beside door H
"""
from __future__ import annotations
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union

from kgeom import (El, box, prism, cyl, sphere, run, worktop, stool, chair, pendant, rrect, stadium,
                   arch_profile, PLINTH, CARCASS_TOP, WORKTOP_TOP, TALL_TOP, WALLCAB, GAP)
import ksite

GAS_D = ksite.GAS_POINT["d"]          # 1.80 (assumed)
SINK_W = ksite.SINK_POINT["w"]        # 2.15
HOB_D0, HOB_D1 = GAS_D - 0.45, GAS_D + 0.45      # 1.35 .. 2.25
HOOD_D0, HOOD_D1 = GAS_D - 0.53, GAS_D + 0.53    # 1.27 .. 2.33 (canopy 1.06 wide)
HOOD_Z0, HOOD_Z1 = 1.62, 2.70                    # 71 cm above the worktop; top = window head line


# ================================================================================================
# shared pieces
# ================================================================================================
def hob(prefix="hob_gas_90"):
    els = [box(prefix, "hob", "appliance", HOB_D0 + 0.02, HOB_D1 - 0.02, 0.06, 0.57, WORKTOP_TOP, WORKTOP_TOP + 0.008)]
    for i, (dd, ww, r) in enumerate([(-0.28, 0.20, 0.045), (-0.28, 0.44, 0.04), (0.0, 0.32, 0.06),
                                     (0.28, 0.20, 0.04), (0.28, 0.44, 0.045)]):
        els.append(cyl(f"{prefix}_burner{i + 1}", "hob_burner", "appliance", GAS_D + dd, ww, r,
                       WORKTOP_TOP + 0.008, WORKTOP_TOP + 0.03, plan=False))
    return els


def hood(mat="hood", band_mat=None):
    poly = rrect(HOOD_D0, 0.0, HOOD_D1, 0.52, r=0.08, corners={"nw", "ne"})
    els = [prism("hood_canopy", mat, "hood", poly, HOOD_Z0 + 0.03, HOOD_Z1)]
    els.append(prism("hood_band", band_mat or mat, "hood", poly, HOOD_Z0, HOOD_Z0 + 0.03, plan=False))
    els.append(box("hood_insert_underside", "appliance_glass", "hood", HOOD_D0 + 0.08, HOOD_D1 - 0.08, 0.06, 0.46,
                   HOOD_Z0 - 0.004, HOOD_Z0, plan=False))
    els.append(box("hood_duct_to_hole", "duct", "hood", GAS_D - 0.07, GAS_D + 0.07, 0.0, 0.10, 2.43, 2.57, plan=False))
    return els


def sink_and_tap(bowl_mat="sink", tap_mat="tap"):
    w0, w1 = SINK_W - 0.38, SINK_W + 0.38
    return [
        box("sink_undermount", bowl_mat, "appliance", 0.10, 0.52, w0, w1, WORKTOP_TOP - 0.004, WORKTOP_TOP + 0.001),
        box("tap_wall_plate", tap_mat, "appliance", 0.000, 0.012, SINK_W - 0.09, SINK_W + 0.09, 1.10, 1.17, plan=False),
        box("tap_wall_spout", tap_mat, "appliance", 0.012, 0.27, SINK_W - 0.012, SINK_W + 0.012, 1.15, 1.175, plan=False),
        cyl("tap_wall_handle_hot", tap_mat, "appliance", 0.04, SINK_W - 0.075, 0.018, 1.115, 1.175, plan=False),
        cyl("tap_wall_handle_cold", tap_mat, "appliance", 0.04, SINK_W + 0.075, 0.018, 1.115, 1.175, plan=False),
    ]


def herbs_on_sill(pot="pot_clay", leaf="leaf"):
    els = []
    for i, d in enumerate([3.05, 3.46, 3.87]):
        els.append(cyl(f"plant_herb_{i + 1}_pot", pot, "furniture", d, -0.055, 0.055, 1.00, 1.11, plan=False))
        e = sphere(f"plant_herb_{i + 1}_leaves", leaf, "furniture", d, -0.055, 1.17, 0.08, plan=False)
        e.g["scale"] = [1, 1, 0.8]
        els.append(e)
    return els


def olive_tree(prefix, d, w, pot="pot_clay", leaf="leaf", trunk="trunk"):
    els = [cyl(prefix + "_pot", pot, "furniture", d, w, 0.24, 0.0, 0.48),
           cyl(prefix + "_trunk", trunk, "furniture", d, w, 0.035, 0.48, 1.45, plan=False)]
    for i, (dd, ww, zz, r) in enumerate([(0, 0, 1.75, 0.38), (0.18, 0.10, 1.55, 0.26), (-0.16, -0.08, 1.60, 0.28),
                                        (0.05, -0.15, 1.95, 0.24)]):
        e = sphere(f"{prefix}_canopy{i + 1}", leaf, "furniture", d + dd, w + ww, zz, r, plan=False)
        els.append(e)
    return els


def b4_light_line():
    # hung on short rods under B4; kept below B4's worst-case bottom (2.78)
    return [box("light_line_B4", "led", "light", 4.97, 5.05, 0.10, 4.05, 2.745, 2.775)]


def window_run(prefix, modules, front, plinth, corner_front_to=1.05):
    els = run(prefix, ("w", 0.0, +1), 0.0, modules, front, plinth)
    # visible part of the blind corner unit
    els.append(box(f"{prefix}_01_corner_front", front, "panel", 0.62 + GAP, corner_front_to - GAP / 2, 0.58, 0.60,
                   PLINTH + GAP / 2, CARCASS_TOP - GAP / 2, plan=False))
    return els


def hall_run(modules, front_low, front_tall, plinth):
    els = [box("tall_hall_wall_00_filler", front_tall, "tall", 0.0, 0.60, 0.62, 0.64, 0.0, TALL_TOP)]
    tall_mods = [m for m in modules if m[3].startswith("tall")]
    low_mods = [m for m in modules if not m[3].startswith("tall")]
    els += run("tall_hall_wall", ("d", 0.0, +1), 0.0, tall_mods, front_tall, plinth)
    els += run("base_hall_wall", ("d", 0.0, +1), 0.0, low_mods, front_low, plinth)
    return els


def splashes(mat, hall_w0=1.24, hall_w1=3.20, window_d1=7.26, window_d0=0.0, hall_top=1.30):
    return [
        box("splash_window_wall_upstand", mat, "splash", window_d0, window_d1, 0.0, 0.015, WORKTOP_TOP, 1.00, plan=False),
        box("splash_behind_hob", mat, "splash", HOOD_D0, HOOD_D1, 0.0, 0.016, 1.00, HOOD_Z0, plan=False),
        box("splash_hall_wall_sink", mat, "splash", 0.0, 0.015, hall_w0, hall_w1, WORKTOP_TOP, hall_top, plan=False),
    ]


def fin(name, mat, d0=0.30, d1=1.25, w0=4.20, w1=4.26):
    t = w1 - w0
    poly = rrect(d0, w0, d1, w1, r=t / 2 - 0.001, corners={"se", "ne"})
    return [prism(name, mat, "screen", poly, 0.0, TALL_TOP)]


def cove(name, d0, d1, w0, w1):
    return box(name, "led", "light", d0, d1, w0, w1, TALL_TOP, TALL_TOP + 0.012, plan=False)


def ceiling_spots(prefix, pts, mat="spot"):
    els = []
    for i, (d, w) in enumerate(pts):
        els.append(cyl(f"{prefix}_{i + 1:02d}", mat, "light", d, w, 0.035, ksite.CEILING - 0.11, ksite.CEILING, plan=False))
    return els


# ================================================================================================
# CONCEPT A - "Quiet Stone": the monolith on the window axis
# ================================================================================================
def concept_a():
    E = []
    # window wall: one 7.26 m horizon, no wall cupboards at all
    E += window_run("base_window_wall", [
        ("01_corner", 0.00, 1.05, "blind"), ("02_spice", 1.05, 1.35, "door"), ("03_hob", HOB_D0, HOB_D1, "hob"),
        ("04", 2.25, 2.71, "drawers3"), ("05", 2.71, 3.21, "drawers2"), ("06", 3.21, 3.71, "drawers2"),
        ("07", 3.71, 4.21, "drawers2"), ("08", 4.21, 4.81, "drawers2"), ("09", 4.81, 5.41, "door"),
        ("10", 5.41, 6.01, "door"), ("11", 6.01, 6.64, "door"),
    ], "front_low", "plinth")
    E.append(worktop("worktop_window_wall", "stone", 0.0, 7.26, 0.0, 0.62))
    E += hob() + hood("hood", "bronze")
    # hall wall: fridge column | bin | sink | dw | oven tower | larder  -> then the oak fin
    E += hall_run([
        ("01_fridge", 0.64, 1.24, "tall_fridge"), ("02_bin", 1.24, 1.70, "door"), ("03_sink", 1.70, 2.60, "door"),
        ("04_dw", 2.60, 3.20, "door"), ("05_oven", 3.20, 3.80, "tall_oven"), ("06_larder", 3.80, 4.19, "tall_larder"),
    ], "front_low", "oak", "plinth")
    E.append(worktop("worktop_hall_wall", "stone", 0.0, 0.62, 1.24, 3.20))
    E += sink_and_tap()
    E += splashes("stone")
    E += fin("screen_door_h_fin", "oak_fluted")
    E.append(box("tall_hall_wall_06_larder_side_north", "oak_fluted", "panel", 0.0, 0.60, 4.18, 4.19, 0.0, TALL_TOP, plan=False))
    # west bay: end-wall pantry, symmetric about the island axis, with a lit arched niche
    E += run("base_end_wall", ("d", 7.26, -1), 0.0, [("01_corner", 0.00, 1.22, "blind")], "front_low", "plinth")
    E.append(box("base_end_wall_01_corner_front", "front_low", "panel", 6.64, 6.66, 0.62 + GAP, 1.22 - GAP / 2,
                 PLINTH + GAP / 2, CARCASS_TOP - GAP / 2, plan=False))
    E.append(worktop("worktop_end_wall_corner", "stone", 6.64, 7.26, 0.62, 1.22))
    E += run("tall_end_wall", ("d", 7.26, -1), 0.0, [("02_freezer", 1.22, 1.82, "tall_fridge"),
                                                      ("04_larder", 2.82, 3.42, "tall_larder")], "oak", "plinth")
    E += run("base_end_wall", ("d", 7.26, -1), 0.0, [("03_niche_base", 1.82, 2.82, "drawers2")], "oak", "plinth")
    E.append(worktop("worktop_niche", "stone", 6.66, 7.22, 1.82, 2.82))
    frame = sbox(1.82, WORKTOP_TOP, 2.82, TALL_TOP).difference(arch_profile(1.87, 2.77, WORKTOP_TOP - 0.01, 1.60))
    E.append(El("niche_end_wall_03_arch_frame", "vprism_d", "oak", "tall", dict(poly=frame, d0=6.64, d1=7.22)))
    E.append(box("niche_end_wall_03_back_zellige", "zellige", "panel", 7.22, 7.26, 1.82, 2.82, WORKTOP_TOP, TALL_TOP, plan=False))
    E.append(box("light_niche_end_wall_03", "led", "light", 6.66, 6.69, 2.17, 2.47, 2.035, 2.045, plan=False))
    # the monolith island: centred on the big window (d 3.46), west end flush with B4 (d 4.91)
    I = dict(d0=2.01, d1=4.91, w0=1.77, w1=2.87)
    E.append(prism("island_top", "stone_island", "island", rrect(I["d0"], I["w0"], I["d1"], I["w1"], r=0.05), 0.85, 0.91))
    E.append(prism("island_end_east", "stone_island", "island",
                   rrect(I["d0"], I["w0"], I["d0"] + 0.06, I["w1"], r=0.05, corners={"sw", "nw"}), 0.0, 0.85))
    E.append(prism("island_end_west", "stone_island", "island",
                   rrect(I["d1"] - 0.06, I["w0"], I["d1"], I["w1"], r=0.05, corners={"se", "ne"}), 0.0, 0.85))
    E.append(box("island_body", "carcass", "island", I["d0"] + 0.06, I["d1"] - 0.06, 1.79, 2.50, 0.08, 0.85))
    E.append(box("island_back_panel", "stone_island", "island", I["d0"] + 0.06, I["d1"] - 0.06, 2.50, 2.52, 0.0, 0.85, plan=False))
    E.append(box("island_plinth", "plinth", "plinth", I["d0"] + 0.06, I["d1"] - 0.06, 1.86, 2.50, 0.0, 0.08, plan=False))
    n = 4
    L = (I["d1"] - 0.06) - (I["d0"] + 0.06)
    for i in range(n):
        a0 = I["d0"] + 0.06 + L * i / n + GAP / 2
        a1 = I["d0"] + 0.06 + L * (i + 1) / n - GAP / 2
        for j, (z0, z1) in enumerate([(0.08, 0.465), (0.465, 0.85)]):
            E.append(box(f"island_front_{i + 1:02d}_{j + 1}", "stone_island", "panel", a0, a1, 1.77, 1.79,
                         z0 + GAP / 2, z1 - GAP / 2, plan=False))
    for i, d in enumerate([2.56, 3.16, 3.76, 4.36]):
        E += stool(f"stool_{i + 1:02d}", d, 3.02, "leather", "bronze")
    # light
    for i, d in enumerate([2.80, 3.46, 4.12]):
        E += pendant(f"light_pendant_island_{i + 1:02d}", d, 2.32, 1.83, 0.15, "alabaster", "bronze")
    E += b4_light_line()
    E += [cove("light_cove_hall_tall", 0.05, 0.55, 3.20, 4.17), cove("light_cove_fridge", 0.05, 0.55, 0.65, 1.23),
          cove("light_cove_end_wall", 6.70, 7.20, 1.23, 3.41)]
    E += ceiling_spots("light_spot_window_run", [(0.55, 0.85), (1.30, 0.85), (2.30, 0.85), (3.10, 0.85),
                                                 (3.85, 0.85), (5.60, 0.85), (6.40, 0.85)])
    E += ceiling_spots("light_spot_hall_run", [(0.85, 1.55), (0.85, 2.15), (0.85, 2.75)])
    # living things
    E += herbs_on_sill() + olive_tree("plant_olive_west", 6.25, 3.55)
    return E


# ================================================================================================
# CONCEPT B - "Clay House": two rooms under one roof (cooking | nook), soft curves
# ================================================================================================
def concept_b():
    E = []
    E += window_run("base_window_wall", [
        ("01_corner", 0.00, 1.05, "blind"), ("02_spice", 1.05, 1.35, "door"), ("03_hob", HOB_D0, HOB_D1, "hob"),
        ("04", 2.25, 2.71, "drawers3"), ("05", 2.71, 3.21, "drawers2"), ("06", 3.21, 3.71, "drawers2"),
        ("07", 3.71, 4.21, "drawers2"), ("08", 4.21, 4.61, "drawers2"),
    ], "front_low", "plinth")
    # rounded open-shelf end at B4
    E.append(prism("open_window_wall_09_round_end", "front_low", "base",
                   rrect(4.61, 0.0, 4.91, 0.60, r=0.30, corners={"ne"}), PLINTH, CARCASS_TOP))
    for k, z in enumerate([0.36, 0.62]):
        E.append(prism(f"open_window_wall_09_shelf_gap_{k + 1}", "shadow", "panel",
                       rrect(4.62, 0.05, 4.90, 0.601, r=0.28, corners={"ne"}), z, z + 0.16, plan=False))
    E.append(prism("open_window_wall_09_plinth", "plinth", "plinth",
                   rrect(4.61, 0.0, 4.86, 0.55, r=0.25, corners={"ne"}), 0.0, PLINTH, plan=False))
    E.append(worktop("worktop_window_wall", "stone", 0, 0, 0, 0,
                     poly=rrect(0.0, 0.0, 4.91, 0.62, r=0.31, corners={"ne"})))
    E += hob() + hood("hood_limewash", "brass")
    # wall cupboards in the corner only (not over the hood: gap 10 cm)
    for i, (d0, d1) in enumerate([(0.0, 0.585), (0.585, 1.17)]):
        E.append(box(f"wallcab_window_wall_{i + 1:02d}", "carcass", "wallcab", d0, d1, 0.0, 0.33, WALLCAB[0], WALLCAB[1]))
        E.append(box(f"wallcab_window_wall_{i + 1:02d}_front", "front_low", "panel", d0 + GAP / 2, d1 - GAP / 2, 0.33, 0.35,
                     WALLCAB[0] + GAP / 2, WALLCAB[1] - GAP / 2, plan=False))
    E.append(box("light_undercab_window_wall", "led", "light", 0.03, 1.14, 0.24, 0.29, WALLCAB[0] - 0.012, WALLCAB[0], plan=False))
    # two open oak shelves on the pier west of the window, with ceramics
    for k, z in enumerate([1.55, 1.95]):
        E.append(prism(f"shelf_window_pier_{k + 1:02d}", "oak", "shelf",
                       rrect(4.31, 0.0, 4.86, 0.24, r=0.10, corners={"nw", "ne"}), z, z + 0.035))
        for j, (dd, r, h) in enumerate([(4.42, 0.06, 0.20), (4.58, 0.045, 0.13), (4.74, 0.07, 0.16)]):
            E.append(cyl(f"decor_ceramic_{k + 1}_{j + 1}", "ceramic", "furniture", dd, 0.12, r, z + 0.035, z + 0.035 + h, plan=False))
    # hall wall: fridge | bin | sink | dw | oven tower, then the soft plaster pier (screen)
    E += hall_run([
        ("01_fridge", 0.64, 1.24, "tall_fridge"), ("02_bin", 1.24, 1.70, "door"), ("03_sink", 1.70, 2.60, "door"),
        ("04_dw", 2.60, 3.20, "door"), ("05_oven", 3.20, 3.80, "tall_oven"),
    ], "front_low", "front_tall", "plinth")
    E.append(worktop("worktop_hall_wall", "stone", 0.0, 0.62, 1.24, 3.20))
    E += sink_and_tap()
    E += splashes("zellige", window_d1=4.91)
    pier = unary_union([sbox(0.0, 3.81, 1.055, 4.19), Point(1.055, 4.0).buffer(0.19, 64)])
    E.append(prism("screen_door_h_pier", "plaster_tadelakt", "screen", pier, 0.0, TALL_TOP))
    # pill island, centred on the window
    E.append(prism("island_top", "stone_island", "island", stadium(2.06, 1.77, 4.86, 2.87), 0.87, 0.91))
    body = stadium(2.09, 1.80, 4.83, 2.84).intersection(sbox(2.0, 1.7, 5.0, 2.50))
    E.append(prism("island_body", "oak_fluted", "island", body, 0.10, 0.87))
    E.append(prism("island_plinth", "plinth", "plinth", stadium(2.15, 1.86, 4.77, 2.78).intersection(sbox(2, 1.7, 5, 2.44)),
                   0.0, 0.10, plan=False))
    for i, d in enumerate([2.86, 3.46, 4.06]):
        E += stool(f"stool_{i + 1:02d}", d, 3.02, "linen", "oak_dark")
    # the nook: curved banquette + round table under the slot window
    seat = unary_union([sbox(5.15, 0.0, 7.26, 0.55), sbox(6.71, 0.0, 7.26, 2.05)])
    seat = seat.buffer(0.30, join_style=1).buffer(-0.30, join_style=1)
    seat = seat.buffer(-0.12, join_style=1).buffer(0.12, join_style=1).intersection(sbox(5.0, 0.0, 7.26, 2.2))
    E.append(prism("bench_nook_base", "plaster_tadelakt", "furniture", seat, 0.0, 0.40))
    E.append(prism("bench_nook_cushion", "linen", "furniture", seat.buffer(-0.02), 0.40, 0.47, plan=False))
    E.append(box("bench_nook_back_window", "linen", "furniture", 5.17, 7.18, 0.0, 0.09, 0.47, 0.90, plan=False))
    E.append(box("bench_nook_back_end", "linen", "furniture", 7.17, 7.26, 0.09, 2.03, 0.47, 0.90, plan=False))
    E.append(cyl("table_nook_top", "oak", "furniture", 6.10, 1.15, 0.55, 0.72, 0.75))
    E.append(cyl("table_nook_pedestal", "oak_dark", "furniture", 6.10, 1.15, 0.07, 0.05, 0.72, plan=False))
    E.append(cyl("table_nook_base", "oak_dark", "furniture", 6.10, 1.15, 0.28, 0.0, 0.05, plan=False))
    E += chair("chair_nook_01", 5.33, 1.32, (1, 0), "linen", "oak_dark")
    E += chair("chair_nook_02", 6.05, 1.97, (0, -1), "linen", "oak_dark")
    # tall pantry on the lobby wall (fronts face the room, nothing past w 4.02)
    E += run("tall_lobby_wall", ("w", 4.02, -1), 0.0, [("01_larder", 5.43, 6.03, "tall_larder"),
                                                        ("02_larder", 6.03, 6.63, "tall_larder"),
                                                        ("03_freezer", 6.63, 7.23, "tall_fridge")], "front_tall", "plinth")
    # light
    for i, d in enumerate([2.96, 3.96]):
        E += pendant(f"light_pendant_island_{i + 1:02d}", d, 2.32, 1.86, 0.24, "paper", "brass", shape="dome")
    E += pendant("light_pendant_nook", 6.10, 1.15, 1.52, 0.22, "paper", "brass", shape="dome")
    E += b4_light_line()
    E += [cove("light_cove_hall_tall", 0.05, 0.55, 3.20, 3.80), cove("light_cove_fridge", 0.05, 0.55, 0.65, 1.23),
          cove("light_cove_lobby", 5.45, 7.21, 3.47, 3.97)]
    E += ceiling_spots("light_spot_window_run", [(1.80, 0.85), (2.60, 0.85), (3.46, 0.85), (4.30, 0.85)])
    E += ceiling_spots("light_spot_hall_run", [(0.85, 1.55), (0.85, 2.15), (0.85, 2.75)])
    E += herbs_on_sill() + olive_tree("plant_olive_west", 6.80, 2.80)
    return E


# ================================================================================================
# CONCEPT C - "Evening Walnut": one long spine (island -> table) across the B4 line
# ================================================================================================
def concept_c():
    E = []
    E += window_run("base_window_wall", [
        ("01_corner", 0.00, 1.05, "blind"), ("02_spice", 1.05, 1.35, "door"),
        ("04", 2.25, 2.71, "drawers3"), ("05", 2.71, 3.21, "drawers2"), ("06", 3.21, 3.71, "drawers2"),
        ("07", 3.71, 4.21, "drawers2"), ("08", 4.21, 4.91, "drawers3"), ("09", 4.91, 5.66, "drawers2"),
        ("10", 5.66, 6.46, "door"), ("11", 6.46, 7.26, "door"),
    ], "front_low", "plinth")
    E.append(worktop("worktop_window_wall_01", "stone", 0.0, HOB_D0, 0.0, 0.62))
    E.append(worktop("worktop_window_wall_02", "stone", HOB_D1, 7.26, 0.0, 0.62))
    # range cooker on the gas point
    E.append(box("range_cooker_90_body", "range_enamel", "appliance", HOB_D0 + 0.01, HOB_D1 - 0.01, 0.02, 0.62, 0.06, 0.88))
    E.append(box("range_cooker_90_top", "hob", "appliance", HOB_D0 + 0.01, HOB_D1 - 0.01, 0.02, 0.62, 0.88, 0.91, plan=False))
    E.append(box("range_cooker_90_oven_door", "appliance_glass", "appliance", HOB_D0 + 0.08, HOB_D1 - 0.08, 0.62, 0.625, 0.22, 0.66, plan=False))
    E.append(box("range_cooker_90_rail", "bronze_dark", "appliance", HOB_D0 + 0.05, HOB_D1 - 0.05, 0.645, 0.665, 0.76, 0.78, plan=False))
    for i, dd in enumerate([-0.32, -0.16, 0.0, 0.16, 0.32]):
        E.append(cyl(f"range_cooker_90_knob{i + 1}", "bronze_dark", "appliance", GAS_D + dd, 0.635, 0.018, 0.80, 0.83, plan=False))
    for i, (dd, ww, r) in enumerate([(-0.28, 0.20, 0.045), (-0.28, 0.44, 0.04), (0.0, 0.32, 0.06),
                                     (0.28, 0.20, 0.04), (0.28, 0.44, 0.045)]):
        E.append(cyl(f"range_cooker_90_burner{i + 1}", "hob_burner", "appliance", GAS_D + dd, ww, r, 0.91, 0.93, plan=False))
    for i, (dd, ww) in enumerate([(-0.40, 0.08), (0.40, 0.08), (-0.40, 0.56), (0.40, 0.56)]):
        E.append(cyl(f"range_cooker_90_foot{i + 1}", "bronze_dark", "appliance", GAS_D + dd, ww, 0.02, 0.0, 0.06, plan=False))
    E += hood("hood", "bronze_dark")
    # wall cupboards: corner + the pier west of the big window (never over a window or the hood)
    for i, (d0, d1) in enumerate([(0.0, 0.585), (0.585, 1.17), (4.26, 4.96), (4.96, 5.66)]):
        E.append(box(f"wallcab_window_wall_{i + 1:02d}", "carcass_light", "wallcab", d0, d1, 0.0, 0.33, WALLCAB[0], WALLCAB[1]))
        E.append(box(f"wallcab_window_wall_{i + 1:02d}_front", "front_upper", "panel", d0 + GAP / 2, d1 - GAP / 2, 0.33, 0.35,
                     WALLCAB[0] + GAP / 2, WALLCAB[1] - GAP / 2, plan=False))
    E.append(box("light_undercab_window_wall_01", "led", "light", 0.03, 1.14, 0.24, 0.29, WALLCAB[0] - 0.012, WALLCAB[0], plan=False))
    E.append(box("light_undercab_window_wall_02", "led", "light", 4.29, 5.63, 0.24, 0.29, WALLCAB[0] - 0.012, WALLCAB[0], plan=False))
    # hall wall
    E += hall_run([
        ("01_fridge", 0.64, 1.24, "tall_fridge"), ("02_bin", 1.24, 1.70, "door"), ("03_sink", 1.70, 2.60, "door"),
        ("04_dw", 2.60, 3.20, "door"), ("05_larder", 3.20, 3.80, "tall_larder"),
    ], "front_low", "walnut", "plinth")
    E.append(worktop("worktop_hall_wall", "stone", 0.0, 0.62, 1.24, 3.20))
    E += sink_and_tap()
    E += splashes("stone")
    # open walnut display, then the fluted walnut fin with a bronze nose
    E.append(box("tall_hall_wall_06_open_side_s", "walnut", "tall", 0.0, 0.60, 3.80, 3.82, 0.0, TALL_TOP))
    E.append(box("tall_hall_wall_06_open_side_n", "walnut", "tall", 0.0, 0.60, 4.17, 4.19, 0.0, TALL_TOP))
    E.append(box("tall_hall_wall_06_open_back", "walnut", "tall", 0.0, 0.02, 3.82, 4.17, 0.0, TALL_TOP))
    for k, z in enumerate([0.10, 0.62, 1.10, 1.55, 1.98, 2.33]):
        E.append(box(f"tall_hall_wall_06_open_shelf_{k + 1}", "walnut", "shelf", 0.02, 0.58, 3.82, 4.17, z, z + 0.02, plan=False))
    E += fin("screen_door_h_fin", "walnut_fluted")
    E.append(box("screen_door_h_fin_nose", "bronze_dark", "screen", 1.235, 1.255, 4.205, 4.255, 0.0, TALL_TOP, plan=False))
    # the spine: stone-topped walnut island (to B4) then a walnut table (from B4)
    E.append(prism("island_top", "stone_island", "island", rrect(2.01, 1.82, 4.91, 2.92, r=0.03), 0.87, 0.91))
    E.append(box("island_body", "walnut", "island", 2.03, 4.89, 1.84, 2.62, 0.08, 0.87))
    E.append(box("island_plinth", "plinth", "plinth", 2.08, 4.84, 1.90, 2.56, 0.0, 0.08, plan=False))
    n = 4
    for i in range(n):
        a0 = 2.03 + 2.86 * i / n + GAP / 2
        a1 = 2.03 + 2.86 * (i + 1) / n - GAP / 2
        for j, (z0, z1) in enumerate([(0.08, 0.30), (0.30, 0.575), (0.575, 0.87)]):
            E.append(box(f"island_front_{i + 1:02d}_{j + 1}", "walnut", "panel", a0, a1, 1.82, 1.84, z0 + GAP / 2, z1 - GAP / 2, plan=False))
    E.append(box("table_spine_top", "walnut", "furniture", 4.91, 6.31, 1.87, 2.87, 0.71, 0.75))
    E.append(box("table_spine_leg_east", "walnut", "furniture", 5.00, 5.05, 1.97, 2.77, 0.0, 0.71, plan=False))
    E.append(box("table_spine_leg_west", "walnut", "furniture", 6.17, 6.22, 1.97, 2.77, 0.0, 0.71, plan=False))
    for i, (d, w, f) in enumerate([(5.26, 1.52, (0, 1)), (5.96, 1.52, (0, 1)), (5.26, 3.22, (0, -1)), (5.96, 3.22, (0, -1))]):
        E += chair(f"chair_spine_{i + 1:02d}", d, w, f, "leather_dark", "bronze_dark")
    for i, d in enumerate([3.06, 3.86]):
        E += stool(f"stool_{i + 1:02d}", d, 3.07, "leather_dark", "bronze_dark")
    # light
    E += pendant("light_pendant_table", 5.71, 2.37, 1.48, None, "bronze_dark", "bronze_dark", shape="linear", length=1.0)
    E.append(box("light_pendant_table_diffuser", "led", "light", 5.23, 6.19, 2.345, 2.395, 1.448, 1.452, plan=False))
    for i, d in enumerate([3.00, 3.92]):
        E += pendant(f"light_pendant_island_{i + 1:02d}", d, 2.37, 1.82, 0.085, "bronze_dark", "bronze_dark", shape="cyl")
        E.append(cyl(f"light_pendant_island_{i + 1:02d}_lens", "led", "light", d, 2.37, 0.07, 1.695, 1.70, plan=False))
    E += b4_light_line()
    E += [cove("light_cove_hall_tall", 0.05, 0.55, 3.20, 4.17), cove("light_cove_fridge", 0.05, 0.55, 0.65, 1.23)]
    E += ceiling_spots("light_spot_window_run", [(2.60, 0.85), (3.46, 0.85), (6.20, 0.85)])
    E += ceiling_spots("light_spot_hall_run", [(0.85, 1.55), (0.85, 2.15), (0.85, 2.75)])
    E += herbs_on_sill() + olive_tree("plant_olive_west", 6.80, 3.55)
    return E


# ================================================================================================
# palettes / materials (hex = design value; NCS = nearest, confirm on a physical sample)
# ================================================================================================
COMMON_MATS = {
    "carcass": {"hex": "#E4DCCD", "rough": 0.7},
    "carcass_light": {"hex": "#E7DFD0", "rough": 0.7},
    "plinth": {"hex": "#3B342D", "rough": 0.9},
    "shadow": {"hex": "#2A241F", "rough": 0.95},
    "appliance_glass": {"hex": "#16171A", "rough": 0.15, "metal": 0.2},
    "hob": {"hex": "#1A1A1C", "rough": 0.35, "metal": 0.3},
    "hob_burner": {"hex": "#2B2A28", "rough": 0.5, "metal": 0.6},
    "duct": {"hex": "#9A9A9A", "rough": 0.5, "metal": 0.8},
    "sink": {"hex": "#8C8478", "rough": 0.5},
    "tap": {"hex": "#8A6A45", "rough": 0.35, "metal": 1.0},
    "led": {"hex": "#FFE6C4", "rough": 0.5, "emissive": "#FFD9A8"},
    "spot": {"hex": "#2D2A27", "rough": 0.6, "metal": 0.4},
    "cord": {"hex": "#2D2A27", "rough": 0.6},
    "pot_clay": {"hex": "#B5704F", "rough": 0.85},
    "leaf": {"hex": "#6F7D52", "rough": 0.8},
    "trunk": {"hex": "#6B5644", "rough": 0.9},
    "ceramic": {"hex": "#D9CDB8", "rough": 0.4},
}

PALETTES = {
    "A": {
        "name": "Quiet Stone",
        "shell": {"wall": "#EAE3D6", "floor": "#D9C9AE", "ceiling": "#EEE8DD", "beam": "#EAE3D6"},
        "mats": {
            "front_low": {"hex": "#E6DDCD", "rough": 0.75},
            "oak": {"hex": "#C3A27A", "rough": 0.6}, "oak_fluted": {"hex": "#C3A27A", "rough": 0.6},
            "stone": {"hex": "#E9E0D0", "rough": 0.35}, "stone_island": {"hex": "#E6DCCB", "rough": 0.35},
            "hood": {"hex": "#E8E0D2", "rough": 0.9}, "bronze": {"hex": "#8A6A45", "rough": 0.35, "metal": 1.0},
            "zellige": {"hex": "#EDE5D6", "rough": 0.15}, "leather": {"hex": "#9C6B48", "rough": 0.55},
            "alabaster": {"hex": "#F3E9DA", "rough": 0.3, "emissive": "#5C4A33"},
        },
        "swatches": [
            ("Walls + ceiling", "Lime plaster, matt", "#EAE3D6", "NCS S 0907-Y30R (≈ F&B Pointing 2003)"),
            ("Low run fronts", "Matt lacquer, warm bone", "#E6DDCD", "NCS S 1005-Y30R"),
            ("Tall elements + fin", "Rift white oak, oiled, fluted", "#C3A27A", "NCS S 2020-Y30R (wood)"),
            ("Worktops + island", "Taj Mahal quartzite, honed 20/60 mm", "#E6DCCB", "NCS S 1005-Y20R (stone)"),
            ("Floor", "Travertino Classico, honed + filled, 60×120", "#D9C9AE", "NCS S 1510-Y20R (stone)"),
            ("Accent", "Brushed bronze (hood band, tap, stools)", "#8A6A45", "RAL 8024 (nearest)"),
            ("Niche back", "Zellige, natural white glaze", "#EDE5D6", "NCS S 0505-Y20R"),
        ],
    },
    "B": {
        "name": "Clay House",
        "shell": {"wall": "#E5D3BD", "floor": "#B87A58", "ceiling": "#ECE1D2", "beam": "#E5D3BD"},
        "mats": {
            "front_low": {"hex": "#9DA28A", "rough": 0.7}, "front_tall": {"hex": "#9DA28A", "rough": 0.7},
            "oak": {"hex": "#B88E62", "rough": 0.6}, "oak_fluted": {"hex": "#B88E62", "rough": 0.6},
            "oak_dark": {"hex": "#6E5038", "rough": 0.6},
            "stone": {"hex": "#E3D6C2", "rough": 0.45}, "stone_island": {"hex": "#E3D6C2", "rough": 0.45},
            "hood_limewash": {"hex": "#E2CFB8", "rough": 0.95}, "brass": {"hex": "#A27D3E", "rough": 0.3, "metal": 1.0},
            "zellige": {"hex": "#B4664A", "rough": 0.12}, "plaster_tadelakt": {"hex": "#D9C3A6", "rough": 0.55},
            "linen": {"hex": "#D8CBB4", "rough": 0.9}, "paper": {"hex": "#F1E6D3", "rough": 0.8, "emissive": "#5E4B33"},
        },
        "swatches": [
            ("Walls + ceiling", "Limewash, sand-clay", "#E5D3BD", "NCS S 1010-Y30R"),
            ("Cabinet fronts", "Matt lacquer, sage-olive", "#9DA28A", "NCS S 3010-G70Y (≈ F&B Treron 292)"),
            ("Island body, shelves", "Fluted oak, natural oil", "#B88E62", "NCS S 3020-Y30R (wood)"),
            ("Worktops + island top", "Honed limestone-look sintered stone, warm sand", "#E3D6C2", "NCS S 1010-Y20R"),
            ("Floor", "Handmade terracotta (cotto), sealed matt", "#B87A58", "NCS S 3040-Y50R"),
            ("Accent", "Unlacquered brass", "#A27D3E", "RAL 1036 (nearest)"),
            ("Splashback", "Zellige, terracotta glaze", "#B4664A", "NCS S 3050-Y70R"),
            ("Screen pier + bench", "Tadelakt / lime plaster, burnished", "#D9C3A6", "NCS S 1515-Y30R"),
        ],
    },
    "C": {
        "name": "Evening Walnut",
        "shell": {"wall": "#E8DCC8", "floor": "#CEC0A8", "ceiling": "#ECE3D4", "beam": "#E8DCC8"},
        "mats": {
            "front_low": {"hex": "#5E4130", "rough": 0.55}, "walnut": {"hex": "#5E4130", "rough": 0.55},
            "walnut_fluted": {"hex": "#5E4130", "rough": 0.55},
            "front_upper": {"hex": "#E6DAC6", "rough": 0.7},
            "stone": {"hex": "#4F3D31", "rough": 0.55}, "stone_island": {"hex": "#4F3D31", "rough": 0.55},
            "hood": {"hex": "#E6DAC6", "rough": 0.9}, "bronze_dark": {"hex": "#5A4632", "rough": 0.35, "metal": 1.0},
            "range_enamel": {"hex": "#2F4A3B", "rough": 0.25, "metal": 0.1},
            "leather_dark": {"hex": "#6A4430", "rough": 0.5}, "tap": {"hex": "#5A4632", "rough": 0.35, "metal": 1.0},
        },
        "swatches": [
            ("Walls + ceiling", "Lime plaster, cream", "#E8DCC8", "NCS S 1005-Y30R (≈ F&B Joa's White 226)"),
            ("Low run + island + table", "American black walnut, oiled", "#5E4130", "NCS S 7020-Y50R (wood)"),
            ("Wall cupboards", "Matt lacquer, cream (light at the top)", "#E6DAC6", "NCS S 1005-Y30R"),
            ("Worktops + island top", "Emperador Dark marble, leathered", "#4F3D31", "NCS S 7010-Y50R (stone)"),
            ("Floor", "Moleanos limestone, honed, 60×90", "#CEC0A8", "NCS S 1510-Y30R (stone)"),
            ("Accent", "Dark bronze (fin nose, hood band, rails)", "#5A4632", "RAL 8019 (nearest)"),
            ("Range cooker", "Enamel, deep olive green", "#2F4A3B", "NCS S 7010-G10Y"),
        ],
    },
}

CONCEPTS = {"A": concept_a, "B": concept_b, "C": concept_c}
