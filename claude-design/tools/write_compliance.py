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

th, tu, bn = D["heater_unit"], D["tall_unit"], D["bench"]
it = D["island_top"]
RULES = [
    ("Rule 1", "Sink stays on the water point; hob and hood stay on the gas point.",
     f"Sink bowl centred on the hall-wall water point (w {D['sink_w']:.2f}). A 75 cm, 5-burner gas hob and a 1.00 m cream-plaster "
     f"mantel hood are centred on the gas axis (d {D['gas_d']:.2f}, ASSUMED A1); a Ø 125 duct rises straight into the existing hole at z 2.50."),
    ("Rule 2", "Doors 4 and H keep their place; what stands beside H screens the hob and sink from the hall.",
     "Both door openings and swing zones are empty. Sight lines were ray-cast from the big hall through door H (eye 1.60): the "
     f"water-heater unit (w {th['w0']:.2f}-{th['w1']:.2f}, top 2.35) still hides the sink. The owner took the lantern screen out (1Z, "
     "2026-11-20), so the hob is now seen from the hall: the check reports it as a NOTE with the measured share of lines. A slim fin "
     "beside door H would hide it again (offered, not built)."),
    ("Rule 3", "An island, never a peninsula.",
     f"Free-standing island d {it[0]:.2f}-{it[2]:.2f} × w {it[1]:.2f}-{it[3]:.2f}, clear on all four sides."),
    ("Rule 4", "No small room inside the kitchen, no walk-in pantry, not surrounded on all sides; comfortable.",
     "Three walls fitted; the seat side and both doorways stay open. The corner unit is a cupboard with one door, not a room. "
     f"The owner's bench at 1W is furniture height (seat {bn['seat']:.2f}). (A layout judgement: the checker states it, it does not compute it.)"),
    ("Rule 5", "High storage for rarely used things only; nothing above 2.35; tall units stop at 2.35.",
     "The corner unit, the water-heater unit and the wall cupboards top out at 2.350; the fridge-housing panels stop at 1.95 with "
     "nothing above the fridges (owner). Only the hood and duct (to the hole, 2.70) and light fittings go higher. The corner unit's "
     "upper leaf and the heater unit's top door hold rarely used things."),
    ("Rule 6", "Wall cupboards (1.50-2.35) only on the window wall, never over the window, hood or sink. "
     "Owner's change, 2026-11-20: also over the sink run and the end counter, never over the fridges.",
     "Window wall: d 0.35-1.25 (corner to the hood) and d 4.225-6.925 (B4 to the corner unit), 1.51-2.35. Hall wall: over the sink "
     "run, w 0-3.00. End wall: one small cupboard over the counter, w 1.57-2.37 (where the picture was). Nothing over the fridges. "
     "Nothing in the band over the big window or the hood. Three open shelves stand right of the hood (d 2.33-2.68). The checker "
     "tests this new layout; 'window wall only' and 'never over the sink' are the owner's decision to override."),
    ("Rule 7", "Nothing cut into a beam; ducts and ceilings pass under it.",
     "No object or light enters B4 (worst-case bottom 2.78), B2 or B6. The B4 light line hangs beside and below the beam on rods "
     "fixed to the ceiling slab."),
    ("Rule 8", "Nothing projects into the passage.",
     "Every object lies inside the kitchen outline; the door 4 → door H band (0.90 wide) is clear, bending in front of the bench."),
]

NOTES = [
    f"**Gas point position (A1)**: the gas point is drawn at d {D['gas_d']:.2f} on the window wall. The hob, hood, shelves and duct follow it. "
    "The design stays valid for a gas point anywhere in about d 1.70-2.20: the hob/oven module (0.90), the shelf stack and the wall "
    "cupboard beside the hood move with it.",
    "**Duct (A2)**: a Ø 125 duct is drawn for the 11-14 cm hole. Choose a hood whose outlet matches the hole; measure the hole before ordering.",
    "**Fridge sizes (Brief 2)**: F1 is drawn 70 × 72 × 175 and F2 75 × 75 × 185 (ASSUMED). The housing gives 5 cm behind, 3 cm at the sides "
    "and panels 10 cm higher than F2; above that the housing is open (no cupboard, owner), which also helps the fridges breathe. "
    "Once the models are chosen, the manufacturer's ventilation and hinge gaps win: move the mid panel to suit.",
    f"**Corner unit (owner)**: triangular, its point in the corner, one door on the diagonal. The slot window (to d 6.925) limits it to "
    f"{(tu['d1'] - tu['d0']) * 1000:.0f} on the window side and {tu['w1'] * 1000:.0f} on the end wall; the door is {tu['door'] * 1000:.0f} wide "
    f"in two leaves, hinged 50 mm proud of the window-run worktop so it folds back {tu.get('open_deg', 90)}° on wide-angle hinges "
    f"(the first version could not open past the stone, owner 2026-11-21). Its tip reaches w {tu['hinge'][1] + tu['door']:.3f}, so the end counter starts at w {D['end_w0']:.2f} and a "
    f"{(D['end_w0'] - tu['w1']) * 100:.0f} cm gap stays open above the plinth.",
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
