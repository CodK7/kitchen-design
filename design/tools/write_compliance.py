"""Write design/compliance-report.md from the results of check_rules.py (_build/checks.json)."""
from __future__ import annotations
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent

RULES = [
    ("Rule 1", "Sink stays on the water point; hob and hood stay on the gas point.",
     "Sink centred on the hall-wall water point; 90 cm gas hob and 106 cm canopy hood centred on the gas axis; duct rises straight into the existing hole."),
    ("Rule 2", "Doors 4 and H keep their place; what stands beside H screens the hob and sink from the hall.",
     "Both door openings and swing zones are empty. A Taupe fluted fin (w 4.20-4.26, to 2.35) stands beside door H next to the oven/larder column; sight lines from the hall were ray-cast through the door opening."),
    ("Rule 3", "An island, never a peninsula.",
     "Free-standing island d 1.82-5.10 × w 1.77-2.87, clear on all four sides."),
    ("Rule 4", "No small room inside the kitchen, no walk-in pantry, not surrounded on all sides; comfortable.",
     "Three walls fitted; the lobby/seat side and both doorways stay open. No enclosed pantry. (A layout judgement: the checker states it, it does not compute it.)"),
    ("Rule 5", "High storage for rarely used things only; nothing above 2.35; tall units stop at 2.35.",
     "Every cabinet, panel, the fridge bridge and the tall units top out at 2.350. Only the hood/duct (to the hole, 2.70) and light fittings go higher."),
    ("Rule 6", "Wall cupboards (1.50-2.35) only on the window wall, never over the window, hood or sink.",
     "One wall-cupboard run on the window wall, d 5.39-7.26, 1.51-2.35. Nothing over the big window, the hood or the sink. Brief 2 reading: 'the window' = the big window, so the cupboards over the slot window are allowed (owner's request)."),
    ("Rule 7", "Nothing cut into a beam; ducts and ceilings pass under it.",
     "No object or light enters B4 (worst-case bottom 2.78), B2 or B6. The B4 light line hangs below the beam."),
    ("Rule 8", "Nothing projects into the passage.",
     "Every object lies inside the kitchen outline; the door 4 → door H band (0.90 wide) is clear."),
]


def main():
    J = json.loads((TOOLS / "_build" / "checks.json").read_text(encoding="utf-8"))
    C = J["checks"]
    L = ["# Compliance report: final design", "",
         f"Model checked: `design/kitchen-design.glb`. Script: `design/tools/check_rules.py` (run `py check_rules.py`).",
         f"Result: **{J['passed']} PASS · {J['failed']} FAIL · {J['notes']} NOTE**. Every value below is measured from the GLB itself.", "",
         "Frame: d = along the window wall from the hall-side wall (0 → 7.26 at the end wall); w = out from the window wall; "
         "z = above the finished floor. All sizes in metres.", "",
         "## HARD-RULES.md §3: rule by rule", "",
         "| Rule | What it asks | How the design meets it | Checks |", "|---|---|---|---|"]
    for key, ask, how in RULES:
        mine = [c for c in C if c["group"] == key]
        st = "FAIL" if any(c["status"] == "FAIL" for c in mine) else ("PASS" + (" + NOTE" if any(c["status"] == "NOTE" for c in mine) else ""))
        L.append(f"| {key} | {ask} | {how} | {st} ({len(mine)}) |")
    L += ["", "## All checks", "", "| # | Status | Source | Check | Measured | Note |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(C, 1):
        cell = lambda s: s.replace("|", "/")
        L.append(f"| {i} | **{c['status']}** | {c['group']} | {cell(c['rule'])} | {cell(c['measured'])} | {cell(c['note'])} |")
    L += ["", "## Notes and open assumptions", "",
          "- **Gas point position (A1)**: the gas point is drawn at d 1.80 on the window wall. The hob, hood and duct follow it. "
          "If the site position differs, the hob/hood module (03_hob, 0.90 wide) moves with it; the run has 0.73 / 0.46 of landing either side.",
          "- **Duct diameter (A2)**: a Ø 14 cm duct is drawn for the 11-14 cm hole. Choose a hood whose outlet matches the hole.",
          "- **Fridge sizes (Brief 2)**: F1 is drawn 70 × 72 × 175 and F2 75 × 75 × 185 (ASSUMED). The surround is built around these "
          "with 5 cm behind, 3 cm at the sides and 10-20 cm on top. Once the models are chosen, the manufacturer's ventilation and "
          "hinge gaps take priority: move the mid panel (w 3.15-3.17) or the bridge to suit.",
          "- **Fridge doors**: both open past 90° because the surround panels sit behind the door rear faces. "
          "F1 opened past about 135° covers F2's door, so the two cannot stand fully open at once.",
          "- **Far-end fridges and the work triangle**: by the owner's answer C1-a, a 60 cm under-counter fridge by the sink is the daily fridge "
          "and makes the triangle (total 4.42). The two tall fridges at the end wall are bulk storage, 5-6 m from the hob and sink.",
          "- **Slot window**: the wall cupboards pass in front of the slot window (sill 1.00, head 1.50). Their bottom (light rail 1.51) "
          "sits just above the window head, so the window still opens and lights the worktop.",
          "- **Tile 1 size**: 60 × 120 is ASSUMED (owner chose the recommended option); book-matched faces are not confirmed with the supplier.",
          "- **Door H screen**: tested from eye height 1.60 through the door H opening, aimed at the hob and sink surfaces and at a pot 18 cm above them. "
          "No sight line reaches either one.", ""]
    out = DESIGN / "compliance-report.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
