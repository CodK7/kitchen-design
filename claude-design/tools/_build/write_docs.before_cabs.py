"""Write cabinet-schedule.md and lighting-plan.md from tools/_build/design.json (the same data the GLB was built from).

  py -3.14 write_docs.py
"""
from __future__ import annotations
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
D = json.loads((TOOLS / "_build" / "design.json").read_text(encoding="utf-8"))
CHK = json.loads((TOOLS / "_build" / "checks.json").read_text(encoding="utf-8"))

# Hinge side is given as seen by a person standing in front of the unit, facing it.
OPENING = {
    "base_window_wall_01": "none (blind corner, reached from W02)",
    "base_window_wall_02": "door hinged right (d 1.05); LeMans shelves swing out",
    "base_window_wall_03": "door hinged right (d 1.35)",
    "base_window_wall_04": "oven drop-down door + bottom drawer",
    "base_window_wall_05": "3 drawers, full extension, soft close",
    "base_window_wall_06": "2 deep drawers",
    "base_window_wall_07": "2 deep drawers",
    "base_window_wall_08": "2 deep drawers",
    "base_window_wall_09": "3 drawers",
    "base_window_wall_10": "3 drawers",
    "base_window_wall_11": "door hinged left (d 5.725), away from the larder",
    "base_window_wall_12": "open",
    "base_window_wall_13": "none (blind corner under the end worktop)",
    "base_hall_wall_01": "open",
    "base_hall_wall_02": "integrated drop-down door",
    "base_hall_wall_03": "pair of doors: left leaf hinged left (w 2.60), right leaf hinged right (w 1.70)",
    "base_hall_wall_04": "pull-out (full extension)",
    "base_end_wall_01": "microwave drawer (top) + pan drawer",
    "base_end_wall_02": "pull-out",
    "wallcab_window_wall_01": "glass door hinged left (d 5.125)",
    "wallcab_window_wall_02": "lift-up front (Blum Aventos HF or equal)",
    "wallcab_window_wall_03": "lift-up front (Blum Aventos HF or equal)",
    "wallcab_window_wall_04": "glass door hinged right (d 7.225)",
    "tall_end_wall_01": "two pairs of 400 leaves opening from the middle: left leaves hinged left (w 0.67), right leaves hinged right (w 1.47)",
    "tall_hall_wall_01": "two doors, both hinged left (w 3.60, the door-H side), 110° hinges",
    "tall_end_wall_fridge_housing": "F1 and F2 doors hinged right (lobby side); bridge: lift-up fronts",
    "island_north_01": "2 fridge drawers",
    "island_north_02": "3 drawers",
    "island_north_03": "3 drawers",
    "island_north_04": "3 drawers",
    "island_south_fluted": "fixed",
    "screen_lantern": "fixed; niche open on the kitchen side",
    "bench_1w": "two pairs of 250 doors opening from the middle (outer leaves hinged at d 1.90 / 3.50, inner at d 2.40 / 3.00); 2 drawers 600",
}
REF = {"window wall": "W", "hall wall": "H", "end wall": "E"}


def ref(m):
    i = m["id"]
    n = i.rsplit("_", 1)[-1]
    if i.startswith("base_"):
        return REF[m["wall"]] + n
    if i.startswith("wallcab_"):
        return "U" + n
    if i.startswith("island_north_"):
        return "I" + n
    return {"tall_end_wall_01": "TU", "tall_hall_wall_01": "H05", "tall_end_wall_fridge_housing": "FH", "island_south_fluted": "IS",
            "screen_lantern": "SC", "bench_1w": "BN"}.get(i, i)


def mm(x):
    return f"{round(x * 1000):d}"


def schedule():
    M = D["modules"]
    groups = [("Window wall (base run, worktop 0.91)", lambda m: m["id"].startswith("base_window_wall")),
              ("Hall wall", lambda m: m["id"].startswith("base_hall_wall") or m["id"] == "tall_hall_wall_01"),
              ("End wall", lambda m: m["id"].startswith(("base_end_wall", "tall_end_wall"))),
              ("Wall cupboards (window wall, over the slot window, 1.51-2.35)", lambda m: m["id"].startswith("wallcab_")),
              ("Island", lambda m: m["id"].startswith("island_")),
              ("Lantern screen and the 1W bench", lambda m: m["id"] in ("screen_lantern", "bench_1w"))]
    L = ["# Cabinet schedule", "",
         "Generated from `tools/_build/design.json` by `tools/write_docs.py`, the same data that builds `kitchen-design.glb`. "
         "Sizes in mm: width × height × depth (depth includes the front). Position: start-end along the wall, in metres "
         "(window wall and wall cupboards: d from the hall-side wall; hall and end walls: w from the window wall).", "",
         "**Hinge side** is given as seen standing in front of the unit, facing it. Every opening front was swept in "
         f"`check_rules.py`: {CHK['passed']} PASS · {CHK['failed']} FAIL · {CHK['notes']} NOTE; no front hits a fixed object, and no "
         "appliance or tall-unit door hits another front when both are open.", "",
         "Finishes: **Taupe** `#8A715C` super-matt (bases, tall units, island, screen core, bench); **Cream** `#E6D7C1` high gloss "
         "(wall cupboards, fridge-housing bridge). Pulls: slim brushed-bronze `#9C7A4F` bars (13 mm), long on drawers, vertical on tall doors. Plinth 150 high, set back 60, "
         "with the toe-kick light line. Carcasses 18 mm, backs 8 mm in a groove, soft-close hinges and runners throughout.", ""]
    for title, pick in groups:
        rows = [m for m in M if pick(m)]
        if not rows:
            continue
        L += [f"## {title}", "", "| Ref | Unit | W × H × D | Position | Front | Opening / hinge side | Contents |", "|---|---|---|---|---|---|---|"]
        for m in rows:
            L.append(f"| {ref(m)} | {m['kind']} | {mm(m['width'])} × {mm(m['height'])} × {mm(m['depth'])} | {m['a0']:.3f}-{m['a1']:.3f} | "
                     f"{m['front']} | {OPENING.get(m['id'], '-')} | {m['contents']} |")
        L.append("")
    carc = [m for m in M if m["id"].startswith(("base_", "wallcab_", "tall_end_wall_01", "tall_hall_wall_01"))]
    widths = {}
    for m in carc:
        widths[mm(m["width"])] = widths.get(mm(m["width"]), 0) + 1
    L += ["## Fillers, panels and worktops", "",
          "| Item | Size / position | Note |", "|---|---|---|",
          "| Window-wall fillers | 10 mm at d 2.70-2.71; 15 mm at d 5.11-5.125 | scribed to the infill wall and the B4 line |",
          "| Hall-wall filler | 30 mm at w 0.62-0.65 | at the corner, behind the window-wall run |",
          "| Larder corner filler | 50 mm at w 0.62-0.67 | lets the left larder leaf clear the window-wall worktop |",
          "| Heater-unit filler | 40 mm at w 3.60-3.64 | between the heater unit and the lantern screen |",
          "| Island end fillers | 30 mm at d 1.93-1.96 and 4.96-4.99 | inside the fluted body |",
          "| Worktops | 20 mm warm Calacatta-look stone `#EAE2D5`, top at 0.91, 600-640 deep, 20 mm upstand to 0.99 | runs round the slot window under its sill |",
          "| Island slab | 60 mm honed stone, d 1.84-5.08 × w 1.82-3.02 (3.24 × 1.20), R200 corners, top 0.91 | knee overhang 0.35 on the stool side |",
          "| Open shelves | 6 stone shelves (worktop stone), 240 deep × 30, at 1.64 / 1.95 / 2.26, d 0.92-1.27 and 2.33-2.68 | lit underneath (L12), decor kept under 2.35 |",
          "| Bench top | 30 mm oiled walnut, d 1.89-3.51 × w 4.98-5.55, at 0.39 | 80 mm velvet seat cushion on it (seat 0.47) |",
          "",
          "## Counts", "",
          f"- Carcasses (bases, wall cupboards, larder, heater unit): {len(carc)}, widths in mm: "
          + ", ".join(f"{k} × {v}" for k, v in sorted(widths.items(), key=lambda kv: int(kv[0]))) + ".",
          "- Island: 4 modules (600, 900, 900, 600) on the cooking side; a fluted taupe panel on the stool side.",
          "- Appliances: 75 cm gas hob, built-under 60 oven, integrated 60 dishwasher, 60 microwave drawer, 2 integrated fridge drawers, "
          "F1 and F2 free-standing fridges, 1.00 m canopy hood inside the plaster mantel, coffee machine on the end worktop.",
          "- Every width is from the standard set (300 / 400 / 450 / 500 / 600 / 800 / 900); bases 600 deep incl. front, wall cupboards 350.", ""]
    (DESIGN / "cabinet-schedule.md").write_text("\n".join(L), encoding="utf-8")
    print("wrote cabinet-schedule.md")


def lighting():
    Ls = D["lights"]
    L = ["# Lighting plan", "",
         "Drawing: `drawings/lighting-plan.png` (also `lighting-plan.pdf`). Generated from `tools/_build/design.json` by `tools/write_docs.py`; "
         "every fitting below exists in `kitchen-design.glb` under the node names given, and the Blender renders light the room with these "
         "same fittings at these same levels.", "",
         "## Idea", "",
         "The windows face north, so daylight is cool, soft and gone early. The lighting answers with warmth placed **inside the architecture**: "
         "a glow above every 2.35 top, a line of light beside B4, a lit reeded-glass lantern at door H, light under the island slab and the bench, "
         "picture lights on the painting and the end-wall art. Ceiling cylinders do the general work only when cooking. Everything is 2400-3000 K "
         "and CRI 90 or better, so food, stone and taupe read true.", "",
         "## Schedule", "",
         "| ID | Fitting | Nodes in the GLB | Qty | Position | Mount height | K | CRI | Beam | Output | Scenes (dim %) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in Ls:
        L.append(f"| {x['id']} | {x['name']} | `{x['nodes']}` | {x['qty']} | {x['pos']} | {x['h']} | {x['cct']} | {x['cri']} | {x['beam']} | "
                 f"{x['lm']} | {x['scenes']} |")
    L += ["", "## Scenes", "",
          "| Scene | What it is for | What carries it |", "|---|---|---|",
          "| **Cooking** | prep, cooking, washing up | L1 ceiling cylinders 100, L5 under-cabinet and L6 hood task 100, L2 pendants 70; the rest low |",
          "| **Daytime** | the north light does the work | L5 at 60, the lantern (L4), niche (L10) and display cabinets (L8) at 30, so the room never looks grey |",
          "| **Evening** | guests, the lantern moment | L7 glow over the 2.35 tops 70, L4 lantern 80, L8 80, L11 picture lights 60, L9 toe and slab glow 60, L12 shelves 70; downlights 20 |",
          "", "## Control and wiring", "",
          "- Every circuit is dimmable (DALI-2 or phase-cut, chosen with the electrician). A scene keypad at door H and one at door 4; positions to confirm on site.",
          "- Night path: L9 toe lights at 10 % on a motion sensor between 22:00 and 06:00.",
          "- LED drivers sit in the voids above the 2.35 tops (reached through the top fronts) and in the bench plinth; nothing is buried in the ceiling over the hob.",
          "- **Beam B4**: nothing is fixed to the beam. The L3 light line hangs on three rods from the ceiling slab, 31 mm clear of the beam's face, its top below the worst-case 2.78.",
          "- Profiles: aluminium with opal diffusers, bronze anodised where seen (L3, L5, L12); recessed in the plinth and slab edge for L9.",
          "- Wet zone: the hood task light (L6) and under-cabinet strip (L5) are IP44 or better.", "",
          "## Open points", "",
          "- Keypad positions and the driver locations need the electrician's layout.",
          "- L1 positions avoid beam B4 and the hood; if the ceiling has services above, shift a cylinder along its row, not across.",
          "- Picture-light output (L11) depends on the final painting; 350 lm at 2700 K, CRI 97 is the starting point.", ""]
    (DESIGN / "lighting-plan.md").write_text("\n".join(L), encoding="utf-8")
    print("wrote lighting-plan.md")


if __name__ == "__main__":
    schedule()
    lighting()
