"""
FINAL DESIGN (Phase 2 + 3): concept A "Quiet Stone", developed with the owner's updates (Brief 2).

  - Taupe (#8A715C, super-matt) low/tall mass + Cream (#E6D7C1, gloss) upper surfaces
  - end wall: tall unit (left, 2.35) | 1.15 landing worktop | two free-standing fridges (right) in a Taupe
    surround with a Cream top bridge 1.95-2.35 (a floor-standing tall housing)
  - under-counter fridge at the hall-run elbow (owner's answer C1-a) keeps the work triangle
  - long free-standing island d 1.82-5.10 on the big window axis, 5 stools
  - wall cupboards over the slot window only (R6 reading), glass display ends, light rail
  - Tile 2 (LYRA BEIGE 60x120, matt) on the floor; Tile 1 (marble-look, ASSUMED 60x120) on the hood wall
    (book-matched on d 1.80), the splash band, the slot-window surround and the hall-run splash

Frame (d, w, z) as in ksite.py.  Run:  py final_design.py
Writes:  design/tools/_build/kitchen-only.glb, design/tools/_build/lights.json, design/kitchen-design.glb
"""
from __future__ import annotations
import json
from pathlib import Path

from shapely.geometry import Polygon, box as sbox

import ksite
import kgeom
from kgeom import (El, box, prism, cyl, sphere, run, worktop, stool, pendant, rrect, surf,
                   PLINTH, CARCASS_TOP, WORKTOP_TOP, TALL_TOP, GAP)
from concepts import (hob, hood, sink_and_tap, herbs_on_sill, b4_light_line, window_run, fin, cove,
                      ceiling_spots, COMMON_MATS, HOB_D0, HOB_D1, HOOD_D0, HOOD_D1, GAS_D)
import textures

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
ROOT = DESIGN.parent
BUILD = TOOLS / "_build"

END = 7.26
# ---- end wall (w from the window wall) ----
TALL_END = (0.62, 1.22)
LANDING = (1.22, 2.37)
PANEL_D0 = 6.55                       # surround panels stand behind the fridge doors (doors open past 90°)
FRIDGE_BACK = 7.21                    # 5 cm rear ventilation
F1 = dict(name="fridge_F1", w0=2.42, w1=3.12, depth=0.72, h=1.75, freezer=0.50)   # ASSUMED 70x72x175
F2 = dict(name="fridge_F2", w0=3.20, w1=3.95, depth=0.75, h=1.85, freezer=0.55)   # ASSUMED 75x75x185
BRIDGE_Z = 1.95
# ---- island ----
ISLAND = dict(d0=1.82, d1=5.10, w0=1.77, w1=2.87, body_w1=2.52)
STOOLS_D = [2.26, 2.86, 3.46, 4.06, 4.66]
STOOL_W = 3.03
PENDANTS_D = [2.56, 3.46, 4.36]
# ---- wall cupboards over the slot window ----
WC_D0, WC_D1 = 5.39, END
WC_RAIL_Z0 = 1.51                     # = top of the 60 cm Tile 1 band (0.91 + 0.60)
WC_Z0 = 1.55                          # carcass bottom (80 cm standard carcass to 2.35)
WC_DEPTH = 0.35
# ---- tiles ----
T1_BAND = (WORKTOP_TOP, WORKTOP_TOP + 0.60)       # 60 cm band = one 60x120 Tile 1 laid horizontally (ASSUMED size)
HOOD_WALL = dict(d0=0.89, d1=2.71, z0=WORKTOP_TOP, z1=2.70)
FLOOR_SETOUT = dict(d0=0.46, w0=1.72)             # cross joint at d 0.46 + 1.2k, long joint at w 1.72 + 0.6k
REVEAL = 0.105                                    # window reveal depth to the glass (shell)

SHELL_COLOURS = {"wall": "#EDE6DB", "floor": "#D9C8AC", "ceiling": "#F1ECE3", "beam": "#EDE6DB"}

MATS = dict(COMMON_MATS)
MATS.update({
    "front_taupe": {"hex": "#8A715C", "rough": 0.85},       # super-matt, anti-fingerprint
    "taupe_fluted": {"hex": "#8A715C", "rough": 0.80},
    "plinth": {"hex": "#5E4D3F", "rough": 0.90},            # recessed plinth, deep Taupe
    "carcass": {"hex": "#E2D6C4", "rough": 0.70},
    "front_cream": {"hex": "#E6D7C1", "rough": 0.10},       # gloss
    "carcass_cream": {"hex": "#E6D7C1", "rough": 0.45},
    "hood": {"hex": "#E6D7C1", "rough": 0.40},              # satin
    "stone": {"hex": "#ECE5DA", "rough": 0.40},             # warm white, soft beige veins, honed
    "stone_island": {"hex": "#ECE5DA", "rough": 0.40},
    "bronze": {"hex": "#A08260", "rough": 0.35, "metal": 1.0},   # champagne / brushed bronze
    "tap": {"hex": "#A08260", "rough": 0.30, "metal": 1.0},
    "glass_bronze": {"hex": "#CBB89C", "rough": 0.05, "alpha": 0.28},
    "glass_shelf": {"hex": "#EAE6DC", "rough": 0.05, "alpha": 0.30},
    "fridge": {"hex": "#CFC6B8", "rough": 0.30, "metal": 0.55},       # champagne inox look (ASSUMED finish)
    "fridge_body": {"hex": "#B9B0A2", "rough": 0.40, "metal": 0.40},
    "leather_taupe": {"hex": "#6E5644", "rough": 0.55},
    "alabaster": {"hex": "#F3E9DA", "rough": 0.30, "emissive": "#5C4A33"},
    "decor_cream": {"hex": "#EDE3D3", "rough": 0.35},
    "decor_taupe": {"hex": "#9C8570", "rough": 0.50},
    "decor_sand": {"hex": "#D8C3A5", "rough": 0.60},
    "tile1_h": {"hex": "#F1EEE8", "rough": 0.12, "tex": "tile1_marble_h"},
    "tile1_v": {"hex": "#F1EEE8", "rough": 0.12, "tex": "tile1_marble_v"},
    "tile2": {"hex": "#D9C8AC", "rough": 0.60, "tex": "tile2_lyra"},
})


# ================================================================================================
# window wall
# ================================================================================================
def window_wall():
    E = window_run("base_window_wall", [
        ("01_corner", 0.00, 1.05, "blind"), ("02_spice", 1.05, 1.35, "door"), ("03_hob", HOB_D0, HOB_D1, "hob"),
        ("04", 2.25, 2.71, "drawers3"), ("05", 2.71, 3.21, "drawers2"), ("06", 3.21, 3.71, "drawers2"),
        ("07", 3.71, 4.21, "drawers2"), ("08", 4.21, 4.81, "drawers2"), ("09", 4.81, 5.41, "drawers2"),
        ("10", 5.41, 6.01, "door"), ("12_corner", 6.06, END, "blind"),
    ], "front_taupe", "plinth")
    E.append(box("base_window_wall_11_filler", "front_taupe", "base", 6.01, 6.06, 0.0, 0.60, PLINTH, CARCASS_TOP))
    # blind corner at the end wall: 60 cm door, the blind part runs behind the tall unit's side
    E.append(box("base_window_wall_12_corner_front", "front_taupe", "panel", 6.06 + GAP / 2, 6.66 - GAP / 2, 0.58, 0.60,
                 PLINTH + GAP / 2, CARCASS_TOP - GAP / 2, plan=False))
    E.append(box("base_window_wall_12_corner_scribe", "front_taupe", "panel", 6.66, END, 0.58, 0.60, PLINTH, CARCASS_TOP,
                 plan=False))
    E.append(worktop("worktop_window_wall", "stone", 0.0, END, 0.0, 0.62))
    E += hob() + hood("hood", "bronze")
    E += [box("light_hood_01", "led", "light", 1.55, 1.65, 0.24, 0.34, 1.612, 1.618, plan=False),
          box("light_hood_02", "led", "light", 1.95, 2.05, 0.24, 0.34, 1.612, 1.618, plan=False)]
    E += wall_cupboards()
    E += herbs_on_sill()
    return E


def wall_cupboards():
    """Over the slot window only (R6 reading). Two 60 doors span the window exactly (d 5.725-6.925),
    glass display ends 30 cm, 3.5 cm end panel and wall scribe, 4 cm light rail under the run."""
    E = []
    t = 0.018
    E.append(box("wallcab_window_wall_00_end_panel", "front_cream", "wallcab", WC_D0, WC_D0 + 0.035, 0.0, WC_DEPTH,
                 WC_RAIL_Z0, TALL_TOP))
    E.append(box("wallcab_window_wall_05_scribe", "front_cream", "wallcab", END - 0.035, END, 0.0, WC_DEPTH,
                 WC_RAIL_Z0, TALL_TOP))
    E.append(box("wallcab_window_wall_00_light_rail", "front_cream", "wallcab", WC_D0 + 0.035, END - 0.035, 0.0, WC_DEPTH,
                 WC_RAIL_Z0 + 0.005, WC_Z0))
    E.append(box("light_undercab_window_wall", "led", "light", WC_D0 + 0.05, END - 0.05, 0.26, 0.30,
                 WC_RAIL_Z0, WC_RAIL_Z0 + 0.005, plan=False))
    units = [("01_display", 5.425, 5.725, True), ("02", 5.725, 6.325, False), ("03", 6.325, 6.925, False),
             ("04_display", 6.925, 7.225, True)]
    for suf, a0, a1, disp in units:
        n = f"wallcab_window_wall_{suf}"
        if not disp:
            E.append(box(n, "carcass_cream", "wallcab", a0, a1, 0.0, WC_DEPTH - 0.02, WC_Z0, TALL_TOP))
            E.append(box(n + "_front", "front_cream", "panel", a0 + GAP / 2, a1 - GAP / 2, WC_DEPTH - 0.02, WC_DEPTH,
                         WC_Z0 + GAP / 2, TALL_TOP - GAP / 2, plan=False))
            continue
        # open carcass so the lit glass shelves read through the glass door
        E.append(box(n + "_back", "carcass_cream", "wallcab", a0, a1, 0.0, t, WC_Z0, TALL_TOP))
        E.append(box(n + "_side_l", "carcass_cream", "wallcab", a0, a0 + t, t, WC_DEPTH - 0.02, WC_Z0, TALL_TOP, plan=False))
        E.append(box(n + "_side_r", "carcass_cream", "wallcab", a1 - t, a1, t, WC_DEPTH - 0.02, WC_Z0, TALL_TOP, plan=False))
        E.append(box(n + "_bottom", "carcass_cream", "wallcab", a0 + t, a1 - t, t, WC_DEPTH - 0.02, WC_Z0, WC_Z0 + t, plan=False))
        E.append(box(n + "_top", "carcass_cream", "wallcab", a0 + t, a1 - t, t, WC_DEPTH - 0.02, TALL_TOP - t, TALL_TOP, plan=False))
        for k, z in enumerate((1.82, 2.08)):
            E.append(box(f"{n}_shelf_{k + 1}", "glass_shelf", "shelf", a0 + t, a1 - t, t, WC_DEPTH - 0.03, z, z + 0.008, plan=False))
        f0, f1 = a0 + GAP / 2, a1 - GAP / 2
        z0, z1 = WC_Z0 + GAP / 2, TALL_TOP - GAP / 2
        fw = 0.02
        E.append(box(n + "_front_glass", "glass_bronze", "panel", f0 + fw, f1 - fw, WC_DEPTH - 0.014, WC_DEPTH - 0.006,
                     z0 + fw, z1 - fw, plan=False))
        for k, (b0, b1, c0, c1) in enumerate(((f0, f0 + fw, z0, z1), (f1 - fw, f1, z0, z1),
                                              (f0 + fw, f1 - fw, z0, z0 + fw), (f0 + fw, f1 - fw, z1 - fw, z1))):
            E.append(box(f"{n}_front_frame_{k + 1}", "bronze", "panel", b0, b1, WC_DEPTH - 0.02, WC_DEPTH, c0, c1, plan=False))
        E.append(box(f"light_display_{suf}", "led", "light", a0 + 0.03, a1 - 0.03, 0.05, 0.28, TALL_TOP - t - 0.006,
                     TALL_TOP - t, plan=False))
        # a few ceramics on the shelves
        dc = (a0 + a1) / 2
        E.append(cyl(f"decor_{suf}_vase", "decor_cream", "furniture", dc - 0.05, 0.16, 0.045, WC_Z0 + t, WC_Z0 + t + 0.20, plan=False))
        E.append(cyl(f"decor_{suf}_cup", "decor_taupe", "furniture", dc + 0.07, 0.17, 0.035, WC_Z0 + t, WC_Z0 + t + 0.08, plan=False))
        b = sphere(f"decor_{suf}_bowl", "decor_sand", "furniture", dc, 0.17, 1.828 + 0.035, 0.09, plan=False)
        b.g["scale"] = [1, 1, 0.42]
        E.append(b)
        E.append(cyl(f"decor_{suf}_jar", "decor_cream", "furniture", dc + 0.02, 0.16, 0.055, 2.088, 2.088 + 0.14, plan=False))
    return E


# ================================================================================================
# hall-side wall (sink on the water point)
# ================================================================================================
def hall_wall():
    E = [box("base_hall_wall_00_filler", "front_taupe", "base", 0.0, 0.60, 0.62, 0.64, PLINTH, CARCASS_TOP)]
    E += run("base_hall_wall", ("d", 0.0, +1), 0.0, [
        ("01_fridge_uc", 0.64, 1.24, "door"), ("02_bin", 1.24, 1.70, "door"), ("03_sink", 1.70, 2.60, "door2"),
        ("04_dw", 2.60, 3.20, "door")], "front_taupe", "plinth")
    E += run("tall_hall_wall", ("d", 0.0, +1), 0.0, [("05_oven", 3.20, 3.80, "tall_oven"),
                                                      ("06_larder", 3.80, 4.19, "tall_larder")], "front_taupe", "plinth")
    E.append(box("tall_hall_wall_06_larder_side_north", "taupe_fluted", "panel", 0.0, 0.60, 4.18, 4.19, 0.0, TALL_TOP, plan=False))
    E.append(worktop("worktop_hall_wall", "stone", 0.0, 0.62, 0.62, 3.20))
    E += sink_and_tap()
    # the screen beside door H: Taupe fluted fin (was oak in Phase 1)
    # core 4.212-4.248; half-round reeds centred on both faces keep the whole fin inside w 4.20-4.26
    E += fin("screen_door_h_fin", "taupe_fluted", w0=4.212, w1=4.248)
    n = 0
    for side, w, d_start in (("s", 4.212, 0.63), ("n", 4.248, 0.36)):
        d = d_start
        while d < 1.20:
            n += 1
            E.append(cyl(f"screen_door_h_fin_reed_{side}_{n:02d}", "taupe_fluted", "screen", d, w, 0.011, 0.06, TALL_TOP - 0.02,
                         plan=False))
            d += 0.03
    E.append(cove("light_cove_hall_tall", 0.05, 0.55, 3.20, 4.17))
    return E


# ================================================================================================
# end wall: tall unit | landing worktop | two free-standing fridges in a surround
# ================================================================================================
def fridge(F):
    p, w0, w1 = F["name"], F["w0"], F["w1"]
    front = FRIDGE_BACK - F["depth"]
    dt = 0.06
    zf = F["h"] - F["freezer"]
    return [
        box(p + "_body", "fridge_body", "appliance", front + dt, FRIDGE_BACK, w0, w1, 0.02, F["h"]),
        box(p + "_door_fridge", "fridge", "appliance", front, front + dt, w0 + 0.003, w1 - 0.003, 0.03, zf - 0.004),
        box(p + "_door_freezer", "fridge", "appliance", front, front + dt, w0 + 0.003, w1 - 0.003, zf + 0.004, F["h"] - 0.004,
            plan=False),
        box(p + "_handle_fridge", "bronze", "appliance", front - 0.035, front, w0 + 0.04, w0 + 0.058, zf - 0.55, zf - 0.08, plan=False),
        box(p + "_handle_freezer", "bronze", "appliance", front - 0.035, front, w0 + 0.04, w0 + 0.058, zf + 0.06, zf + 0.30, plan=False),
    ]


def end_wall():
    E = run("tall_end_wall", ("d", END, -1), 0.0, [("01_larder", TALL_END[0], TALL_END[1], "tall_larder")],
            "front_taupe", "plinth")
    E += run("base_end_wall", ("d", END, -1), 0.0, [("02", 1.22, 1.82, "drawers2"), ("03", 1.82, 2.32, "drawers3")],
             "front_taupe", "plinth")
    E.append(box("base_end_wall_04_filler", "front_taupe", "base", END - 0.60, END, 2.32, 2.37, PLINTH, CARCASS_TOP))
    E.append(worktop("worktop_end_wall", "stone", END - 0.62, END, LANDING[0], LANDING[1]))
    # surround (Taupe) + top bridge (Cream gloss): a floor-standing tall housing, top 2.35 (C2, C3)
    E.append(box("tall_end_wall_fridge_surround_left", "front_taupe", "tall", PANEL_D0, END, 2.37, 2.39, 0.0, TALL_TOP))
    E.append(box("tall_end_wall_fridge_surround_mid", "front_taupe", "tall", PANEL_D0, END, 3.15, 3.17, 0.0, BRIDGE_Z))
    E.append(box("tall_end_wall_fridge_surround_right", "front_taupe", "tall", PANEL_D0, END, 4.00, 4.02, 0.0, TALL_TOP))
    E.append(box("tall_end_wall_fridge_bridge", "carcass_cream", "tall", PANEL_D0 + 0.02, END, 2.39, 4.00, BRIDGE_Z, TALL_TOP))
    for k, (a0, a1) in enumerate(((2.39, 3.16), (3.16, 4.00))):
        E.append(box(f"tall_end_wall_fridge_bridge_front{k + 1}", "front_cream", "panel", PANEL_D0, PANEL_D0 + 0.02,
                     a0 + GAP / 2, a1 - GAP / 2, BRIDGE_Z + GAP / 2, TALL_TOP - GAP / 2, plan=False))
    E += fridge(F1) + fridge(F2)
    E += [cove("light_cove_end_tall", END - 0.56, END - 0.06, 0.63, 1.21),
          cove("light_cove_fridge_bridge", PANEL_D0 + 0.06, END - 0.06, 2.40, 3.99)]
    # a little life on the landing worktop
    for k, (w, r, h, m) in enumerate(((1.42, 0.06, 0.24, "decor_cream"), (1.56, 0.05, 0.16, "decor_taupe"),
                                      (1.68, 0.045, 0.11, "decor_sand"))):
        E.append(cyl(f"decor_landing_jar_{k + 1}", m, "furniture", END - 0.16, w, r, WORKTOP_TOP, WORKTOP_TOP + h, plan=False))
    return E


# ================================================================================================
# the island (centred on the big window axis d 3.46, far end flush with B4)
# ================================================================================================
def island():
    I = ISLAND
    E = []
    E.append(prism("island_top", "stone_island", "island", rrect(I["d0"], I["w0"], I["d1"], I["w1"], r=0.05), 0.85, 0.91))
    E.append(prism("island_end_east", "stone_island", "island",
                   rrect(I["d0"], I["w0"], I["d0"] + 0.06, I["w1"], r=0.05, corners={"sw", "nw"}), 0.0, 0.85))
    E.append(prism("island_end_west", "stone_island", "island",
                   rrect(I["d1"] - 0.06, I["w0"], I["d1"], I["w1"], r=0.05, corners={"se", "ne"}), 0.0, 0.85))
    a0, a1 = I["d0"] + 0.06, I["d1"] - 0.06
    E.append(box("island_body", "carcass", "island", a0, a1, I["w0"] + 0.02, I["body_w1"] - 0.02, 0.08, 0.85))
    E.append(box("island_back_panel", "front_taupe", "island", a0, a1, I["body_w1"] - 0.02, I["body_w1"], 0.0, 0.85, plan=False))
    E.append(box("island_plinth", "plinth", "plinth", a0, a1, I["w0"] + 0.09, I["body_w1"] - 0.02, 0.0, 0.08, plan=False))
    n = 4                                              # four 79 cm bays (80 cm units less the waterfall ends)
    L = a1 - a0
    for i in range(n):
        b0 = a0 + L * i / n + GAP / 2
        b1 = a0 + L * (i + 1) / n - GAP / 2
        for j, (z0, z1) in enumerate([(0.08, 0.40), (0.40, 0.85)]):
            E.append(box(f"island_front_{i + 1:02d}_{j + 1}", "front_taupe", "panel", b0, b1, I["w0"], I["w0"] + 0.02,
                         z0 + GAP / 2, z1 - GAP / 2, plan=False))
    E.append(box("light_plinth_island", "led", "light", a0 + 0.10, a1 - 0.10, I["w0"] + 0.08, I["w0"] + 0.09, 0.074, 0.079,
                 plan=False))
    for i, d in enumerate(STOOLS_D):
        E += stool(f"stool_{i + 1:02d}", d, STOOL_W, "leather_taupe", "bronze")
    for i, d in enumerate(PENDANTS_D):
        E += pendant(f"light_pendant_island_{i + 1:02d}", d, (I["w0"] + I["w1"]) / 2, 1.83, 0.16, "alabaster", "bronze")
    # a bowl on the island
    b = sphere("decor_island_bowl", "decor_sand", "furniture", 3.05, 2.30, WORKTOP_TOP + 0.05, 0.17, plan=False)
    b.g["scale"] = [1, 1, 0.33]
    E.append(b)
    E.append(cyl("decor_island_vase", "decor_cream", "furniture", 3.95, 2.25, 0.06, WORKTOP_TOP, WORKTOP_TOP + 0.26, plan=False))
    for k, (dd, ww, zz, r) in enumerate(((0.0, 0.0, 0.42, 0.10), (0.06, 0.04, 0.36, 0.07), (-0.05, -0.03, 0.38, 0.07))):
        e = sphere(f"decor_island_vase_branch_{k + 1}", "leaf", "furniture", 3.95 + dd, 2.25 + ww, WORKTOP_TOP + zz, r, plan=False)
        e.g["scale"] = [1, 1, 1.4]
        E.append(e)
    return E


# ================================================================================================
# light that is not part of a unit
# ================================================================================================
def ceiling_lights():
    E = b4_light_line()
    E += ceiling_spots("light_spot_window_run", [(0.55, 0.80), (1.30, 0.80), (2.30, 0.80), (3.10, 0.80), (3.82, 0.80),
                                                 (4.50, 0.80), (5.75, 0.80), (6.45, 0.80)])
    E += ceiling_spots("light_spot_hall_run", [(0.85, 0.95), (0.85, 1.55), (0.85, 2.15), (0.85, 2.75)])
    E += ceiling_spots("light_spot_end_wall", [(6.25, 1.75), (5.95, 3.55)])
    E += ceiling_spots("light_spot_passage", [(1.55, 4.90), (2.90, 4.90), (4.20, 4.90)])
    return E


# ================================================================================================
# tiles (flat textured surfaces, 3 mm off the wall / floor)
# ================================================================================================
def uv_h(a0, b0=WORKTOP_TOP):
    return dict(a0=a0, b0=b0, su=2.40, sv=1.20)


def tiles():
    E = []
    o = 0.003
    z0, z1 = T1_BAND
    W = ksite.WINDOW_BIG
    S = ksite.WINDOW_SLOT
    # ---- window wall (plane w = 0, facing +w)
    E.append(surf("tile1_window_wall_band_01", "tile1_h", "finish", "w", o, +1, sbox(0.0, z0, HOOD_WALL["d0"], z1),
                  uv_h(HOOD_WALL["d0"] - 1.20)))
    hw = HOOD_WALL
    uvv = dict(a0=0, b0=hw["z0"], su=1.20, sv=2.40, mirror=GAS_D)        # book-matched on the hob axis
    E.append(surf("tile1_hood_wall_left", "tile1_v", "finish", "w", o, +1, sbox(hw["d0"], hw["z0"], GAS_D, hw["z1"]), uvv))
    E.append(surf("tile1_hood_wall_right", "tile1_v", "finish", "w", o, +1, sbox(GAS_D, hw["z0"], hw["d1"], hw["z1"]), uvv))
    axis = (W["d0"] + W["d1"]) / 2
    E.append(surf("tile1_big_window_upstand", "tile1_h", "finish", "w", o, +1, sbox(W["d0"], z0, W["d1"], W["sill"]),
                  uv_h(axis - 1.20)))
    E.append(surf("tile1_big_window_sill", "tile1_h", "finish", "z", W["sill"] + 0.002, +1,
                  sbox(W["d0"], -REVEAL, W["d1"], 0.0), dict(a0=axis - 1.20, b0=-REVEAL, su=2.40, sv=1.20)))
    E.append(surf("tile1_window_wall_band_02", "tile1_h", "finish", "w", o, +1, sbox(W["d1"], z0, WC_D0, z1), uv_h(W["d1"])))
    # slot window zone: joints on the two jambs (d 5.725, 6.925), veins wrap round the reveals
    E.append(surf("tile1_slot_band_left", "tile1_h", "finish", "w", o, +1, sbox(WC_D0, z0, S["d0"], z1), uv_h(S["d0"])))
    E.append(surf("tile1_slot_band_under", "tile1_h", "finish", "w", o, +1, sbox(S["d0"], z0, S["d1"], S["sill"]), uv_h(S["d0"])))
    E.append(surf("tile1_slot_band_right", "tile1_h", "finish", "w", o, +1, sbox(S["d1"], z0, END, z1), uv_h(S["d0"])))
    E.append(surf("tile1_slot_reveal_jamb_left", "tile1_h", "finish", "d", S["d0"] + 0.002, +1,
                  sbox(-REVEAL, S["sill"], 0.0, S["head"]), uv_h(0.0)))
    E.append(surf("tile1_slot_reveal_jamb_right", "tile1_h", "finish", "d", S["d1"] - 0.002, -1,
                  sbox(-REVEAL, S["sill"], 0.0, S["head"]), uv_h(0.0)))
    E.append(surf("tile1_slot_reveal_head", "tile1_h", "finish", "z", S["head"] - 0.002, -1,
                  sbox(S["d0"], -REVEAL, S["d1"], 0.0), dict(a0=S["d0"], b0=-REVEAL, su=2.40, sv=1.20)))
    E.append(surf("tile1_slot_reveal_sill", "tile1_h", "finish", "z", S["sill"] + 0.002, +1,
                  sbox(S["d0"], -REVEAL, S["d1"], 0.0), dict(a0=S["d0"], b0=-REVEAL, su=2.40, sv=1.20)))
    # slim champagne-bronze edge trim round the slot window (reference 05)
    tr = 0.010
    for k, (a0, a1, c0, c1) in enumerate(((S["d0"] - tr, S["d0"], S["sill"], S["head"]), (S["d1"], S["d1"] + tr, S["sill"], S["head"]),
                                          (S["d0"] - tr, S["d1"] + tr, S["sill"] - tr, S["sill"]),
                                          (S["d0"] - tr, S["d1"] + tr, S["head"], S["head"] + tr))):
        E.append(box(f"trim_slot_window_{k + 1}", "bronze", "finish", a0, a1, 0.0, 0.006, c0, c1, plan=False))
    # ---- end wall (plane d = 7.26, facing -d)
    E.append(surf("tile1_end_wall_corner", "tile1_h", "finish", "d", END - o, -1, sbox(0.0, z0, TALL_END[0], z1), uv_h(0.0)))
    E.append(surf("tile1_end_wall_landing", "tile1_h", "finish", "d", END - o, -1, sbox(LANDING[0], z0, LANDING[1], z1),
                  uv_h(LANDING[0])))
    # ---- hall-side wall (plane d = 0, facing +d): joints at w 1.55 / 2.75 = centred on the sink (w 2.15)
    E.append(surf("tile1_hall_wall_splash", "tile1_h", "finish", "d", o, +1, sbox(0.0, z0, 3.20, z1),
                  uv_h(ksite.SINK_POINT["w"] - 0.60)))
    # ---- floor: Tile 2, stack bond, long side along d, set out on the window / island axis
    E.append(surf("tile2_floor", "tile2", "finish", "z", 0.002, +1, Polygon(ksite.OUTLINE),
                  dict(a0=FLOOR_SETOUT["d0"], b0=FLOOR_SETOUT["w0"], su=2.40, sv=1.20)))
    return E


# ================================================================================================
def elements():
    E = window_wall() + hall_wall() + end_wall() + island() + ceiling_lights() + tiles()
    return E


def materials():
    tex = textures.build()
    M = {}
    for k, v in MATS.items():
        v = dict(v)
        if "tex" in v:
            v["tex"] = str(tex[v["tex"]])
        M[k] = v
    return M


def build(verbose=True):
    import build_concepts as BC
    from glb_merge import merge_glb
    BUILD.mkdir(parents=True, exist_ok=True)
    E = elements()
    M = materials()
    only = BUILD / "kitchen-only.glb"
    kgeom.export_glb(E, M, str(only))
    lights = BC.lights_json(E, "final")
    (BUILD / "lights.json").write_text(json.dumps(dict(shell=SHELL_COLOURS, lights=lights), indent=1), encoding="utf-8")
    out = DESIGN / "kitchen-design.glb"
    merge_glb(ROOT / "base-shell.glb", only, out)
    if verbose:
        print(f"{len(E)} elements, {len(lights)} light sources")
        print(f"wrote {only} ({only.stat().st_size // 1024} KB) and {out} ({out.stat().st_size // 1024} KB)")
    return E, M


if __name__ == "__main__":
    build()
