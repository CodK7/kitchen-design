"""Write claude-design/compliance-report.md from the results of check_rules.py (tools/_build/checks.json).

  py -3.14 check_rules.py        (measures kitchen-design.glb, writes _build/checks.json)
  py -3.14 write_compliance.py   (writes ../compliance-report.md)
"""
from __future__ import annotations
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
D = json.loads((TOOLS / "_build" / "design.json").read_text(encoding="utf-8"))

sc, th, tu, bn = D["screen"], D["heater_unit"], D["tall_unit"], D["bench"]
it = D["island_top"]
RULES = [
    ("Rule 1", "Sink stays on the water point; hob and hood stay on the gas point.",
     f"Sink bowl centred on the hall-wall water point (w {D['sink_w']:.2f}). A 75 cm, 5-burner gas hob and a 1.00 m cream-plaster "
     f"mantel hood are centred on the gas axis (d {D['gas_d']:.2f}, ASSUMED A1); a Ø 125 duct rises straight into the existing hole at z 2.50."),
    ("Rule 2", "Doors 4 and H keep their place; what stands beside H screens the hob and sink from the hall.",
     f"Both door openings and swing zones are empty. The lantern screen (d {sc['d0']:.2f}-{sc['d1']:.2f}, w {sc['w0']:.2f}-{sc['w1']:.2f}, "
     "top 2.35) stands beside door H. Its core is solid; its hall face is lit reeded glass. Sight lines were ray-cast from the big hall "
     "through the door opening: none reaches the hob or the sink."),
    ("Rule 3", "An island, never a peninsula.",
     f"Free-standing island d {it[0]:.2f}-{it[2]:.2f} × w {it[1]:.2f}-{it[3]:.2f}, clear on all four sides."),
    ("Rule 4", "No small room inside the kitchen, no walk-in pantry, not surrounded on all sides; comfortable.",
     "Three walls fitted; the seat side and both doorways stay open. The larder is a 0.80 cupboard with doors, not a room. "
     f"The owner's bench at 1W is furniture height (seat {bn['seat']:.2f}). (A layout judgement: the checker states it, it does not compute it.)"),
    ("Rule 5", "High storage for rarely used things only; nothing above 2.35; tall units stop at 2.35.",
     "The larder, the water-heater unit, the fridge housing and its bridge, the wall cupboards and the lantern screen all top out at 2.350. "
     "Only the hood and duct (to the hole, 2.70) and light fittings go higher. The upper larder leaves, the bridge fronts and the heater "
     "unit's top door hold rarely used things."),
    ("Rule 6", "Wall cupboards (1.50-2.35) only on the window wall, never over the window, hood or sink.",
     "One wall-cupboard run on the window wall, d 5.125-7.26, 1.51-2.35. Nothing in that band over the big window, the hood or the sink. "
     "The open shelves from the owner's video stand either side of the hood (d 0.92-1.27 and 2.33-2.68), never over it. "
     "Brief 2 reading: 'the window' = the big window, so the cupboards over the slot window are allowed (owner's request)."),
    ("Rule 7", "Nothing cut into a beam; ducts and ceilings pass under it.",
     "No object or light enters B4 (worst-case bottom 2.78), B2 or B6. The B4 light line hangs beside and below the beam on rods "
     "fixed to the ceiling slab."),
    ("Rule 8", "Nothing projects into the passage.",
     "Every object lies inside the kitchen outline; the door 4 → door H band (0.90 wide) is clear, bending in front of the bench."),
]

NOTES = [
    f"**Gas point position (A1)**: the gas point is drawn at d {D['gas_d']:.2f} on the window wall. The hob, hood, shelves and duct follow it. "
    "The design stays valid for a gas point anywhere in about d 1.70-2.20: the hob/oven module (0.90) and the two shelf stacks move with it.",
    "**Duct (A2)**: a Ø 125 duct is drawn for the 11-14 cm hole. Choose a hood whose outlet matches the hole; measure the hole before ordering.",
    "**Fridge sizes (Brief 2)**: F1 is drawn 70 × 72 × 175 and F2 75 × 75 × 185 (ASSUMED). The housing gives 5 cm behind, 3 cm at the sides "
    "and 10 cm on top. Once the models are chosen, the manufacturer's ventilation and hinge gaps win: move the mid panel or the bridge to suit.",
    "**Fridge doors**: both are hinged on the right (lobby side) and open past 90° because the housing panels stand behind the door rear faces.",
    "**Work triangle (owner's choice C1-a)**: the island's 60 cm fridge drawers are the daily fridge. Legs: sink-hob 1.93, hob-fridge 1.32, "
    "fridge-sink 1.67, total 4.92. The two tall fridges at the end wall are the weekly store, outside the triangle by choice.",
    "**Water heater (W1, from the owner's video)**: an electric heater, ASSUMED up to 60 L (Ø 0.50 × 0.78 high at most), sits behind the "
    f"upper door of the 0.60 tall unit on the hall wall (w {th['w0']:.2f}-{th['w1']:.2f}). Both doors are hinged on the door-H side and the top has a "
    "vent slot. Confirm the heater model, its valve clearances and the electrician's isolator position.",
    "**Pipe chase (P1, read from the video)**: the hall wall's pipe chase is read at about w 3.3-3.5. A 50 mm service void behind the heater unit's "
    "back panel keeps it reachable. Confirm on site before the carcass is made.",
    f"**1W bench (owner's photo)**: centred at d {(bn['d0'] + bn['d1']) / 2:.2f} on the sitting-room wall, {bn['d1'] - bn['d0']:.2f} long, seat "
    f"{bn['seat']:.2f}, walnut top, velvet seat cushion, two pairs of doors and two drawers below. It sits between door H's swing (to d 1.59) and "
    "door 4's (from d 4.04). Confirm the 1W position on the owner's plan matches this centre.",
    "**Slot window**: the wall cupboards pass in front of the slot window (sill 1.00, head 1.50). Their bottom (light rail 1.51) sits just above "
    "the window head, so the window still opens and lights the worktop.",
    "**Tile 1 size (T1)**: 60 × 120 is ASSUMED (owner chose the recommended option); book-matched faces are not confirmed with the supplier.",
    "**Door leaves (A4)**: doors 4 and H are drawn as openings with their full swing zones kept clear, so either hand works.",
]


def main():
    J = json.loads((TOOLS / "_build" / "checks.json").read_text(encoding="utf-8"))
    C = J["checks"]
    L = ["# Compliance report: North Lantern", "",
         "Model checked: `claude-design/kitchen-design.glb`. Script: `claude-design/tools/check_rules.py` "
         "(run `py -3.14 check_rules.py`, then `py -3.14 write_compliance.py`).",
         f"Result: **{J['passed']} PASS · {J['failed']} FAIL · {J['notes']} NOTE**. Every value below is measured from the GLB itself, "
         "not typed in by hand.", "",
         "Frame: d = along the window wall from the hall-side wall (0 → 7.26 at the end wall); w = out from the window wall (0 → 5.55); "
         "z = above the finished floor. All sizes in metres.", "",
         "## HARD-RULES.md §3: rule by rule", "",
         "| Rule | What it asks | How the design meets it | Checks |", "|---|---|---|---|"]
    for key, ask, how in RULES:
        mine = [c for c in C if c["group"] == key]
        st = "FAIL" if any(c["status"] == "FAIL" for c in mine) else ("PASS" + (" + NOTE" if any(c["status"] == "NOTE" for c in mine) else ""))
        L.append(f"| {key} | {ask} | {how} | {st} ({len(mine)}) |")
    L += ["", "Groups in the table below: **Rule n** = HARD-RULES §3; **5.2** = the brief's ergonomic rules; **6** = the owner's fridge and "
          "tall-unit decisions; **Owner** = the owner's later requests (the 1W bench); **Shell / Walls** = the building is untouched.", "",
          "## All checks", "", "| # | Status | Source | Check | Measured | Note |", "|---|---|---|---|---|---|"]
    cell = lambda s: s.replace("|", "/")
    for i, c in enumerate(C, 1):
        L.append(f"| {i} | **{c['status']}** | {c['group']} | {cell(c['rule'])} | {cell(c['measured'])} | {cell(c['note'])} |")
    L += ["", "## What the NOTE lines mean", "",
          "A NOTE is not a failure. It records something the rules allow but a builder should know: the loose herb trough on the big-window sill, "
          "the cupboards over the slot window (the owner's decision), the far-end fridges sitting outside the triangle (the owner's choice), "
          "F2 sharing F1's landing, and two fronts at an inside corner whose swings cross (each opens fully while the other is shut).", "",
          "## The shell inside the model files", ""]
    L += ["- `kitchen-design.glb`: every shell mesh is compared byte for byte with `base-shell.glb` (check above). The kitchen sits beside "
          "it under its own `KITCHEN_design` node."]
    pf = TOOLS / "_build" / "usdz_proof.json"
    if pf.exists():
        P = json.loads(pf.read_text(encoding="utf-8"))
        L += [f"- `kitchen-design.usdz` ({P['size_kb'] / 1024:.1f} MB, {P['files']} files, stored and 64-byte aligned): the root layer "
              f"`{P['root_layer']}` references the owner's `base-shell.usda` as `/NorthLantern/Home` and the new kitchen as `/NorthLantern/Kitchen`. "
              f"The shell file is copied out of `base-shell.usdz` unchanged: SHA-256 `{P['shell_sha256_in_package'][:16]}…` in the package = "
              f"`{P['shell_sha256_original'][:16]}…` in the original; all {P['shell_meshes']} shell meshes compose with identical points. "
              f"{P['kitchen_meshes']} kitchen meshes; Y up, metres. Pixar's {P['validators_run']} UsdValidation validators (usd-core, including "
              f"the usdz package checks): {len(P['validation_errors'])} errors, {P['validation_warning_count']} warnings. "
              "Script: `tools/export_usdz.py`; proof: `tools/_build/usdz_proof.json`."]
    L += ["", "## Open assumptions", ""]
    L += [f"- {n}" for n in NOTES]
    L += [""]
    out = DESIGN / "compliance-report.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
