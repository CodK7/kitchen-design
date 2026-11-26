# Compliance report: North Lantern

Model checked: `claude-design/kitchen-design.glb`. Script: `claude-design/tools/check_rules.py` (run `py -3.14 check_rules.py`, then `py -3.14 write_compliance.py`).
Result: **51 PASS · 0 FAIL · 6 NOTE**. Every value below is measured from the GLB itself, not typed in by hand.

Frame: d = along the window wall from the hall-side wall (0 → 7.26 at the end wall); w = out from the window wall (0 → 5.55); z = above the finished floor. All sizes in metres.

## HARD-RULES.md §3: rule by rule

| Rule | What it asks | How the design meets it | Checks |
|---|---|---|---|
| Rule 1 | Sink stays on the water point; hob and hood stay on the gas point. | Sink bowl centred on the hall-wall water point (w 2.15). A 75 cm, 5-burner gas hob and a 1.00 m cream-plaster mantel hood are centred on the gas axis (d 1.80, ASSUMED A1); a Ø 125 duct rises straight into the existing hole at z 2.50. | PASS (4) |
| Rule 2 | Doors 4 and H keep their place; what stands beside H screens the hob and sink from the hall. | Both door openings and swing zones are empty. Sight lines were ray-cast from the big hall through door H (eye 1.60): the water-heater unit (w 3.00-3.60, top 2.35) still hides the sink. The owner took the lantern screen out (1Z, 2026-11-20), so the hob is now seen from the hall: the check reports it as a NOTE with the measured share of lines. A slim fin beside door H would hide it again (offered, not built). | PASS + NOTE (4) |
| Rule 3 | An island, never a peninsula. | Free-standing island d 1.84-5.08 × w 1.82-3.02, clear on all four sides. | PASS (1) |
| Rule 4 | No small room inside the kitchen, no walk-in pantry, not surrounded on all sides; comfortable. | Three walls fitted; the seat side and both doorways stay open. The corner unit is a cupboard with one door, not a room. The owner's bench at 1W is furniture height (seat 0.47). (A layout judgement: the checker states it, it does not compute it.) | PASS (1) |
| Rule 5 | High storage for rarely used things only; nothing above 2.35; tall units stop at 2.35. | The corner unit, the water-heater unit and the wall cupboards top out at 2.350; the fridge-housing panels stop at 1.95 with nothing above the fridges (owner). Only the hood and duct (to the hole, 2.70) and light fittings go higher. The corner unit's upper leaf and the heater unit's top door hold rarely used things. | PASS (2) |
| Rule 6 | Wall cupboards (1.50-2.35) only on the window wall, never over the window, hood or sink. Owner's change, 2026-11-20: also over the sink run and the end counter, never over the fridges. | Window wall: d 0.35-1.25 (corner to the hood) and d 4.225-6.925 (B4 to the corner unit), 1.51-2.35. Hall wall: over the sink run, w 0-3.00. End wall: one small cupboard over the counter, w 1.57-2.37 (where the picture was). Nothing over the fridges. Nothing in the band over the big window or the hood. Three open shelves stand right of the hood (d 2.33-2.68). The checker tests this new layout; 'window wall only' and 'never over the sink' are the owner's decision to override. | PASS + NOTE (3) |
| Rule 7 | Nothing cut into a beam; ducts and ceilings pass under it. | No object or light enters B4 (worst-case bottom 2.78), B2 or B6. The B4 light line hangs beside and below the beam on rods fixed to the ceiling slab. | PASS (3) |
| Rule 8 | Nothing projects into the passage. | Every object lies inside the kitchen outline; the door 4 → door H band (0.90 wide) is clear, bending in front of the bench. | PASS (1) |

Groups in the table below: **Rule n** = HARD-RULES §3; **5.2** = the brief's ergonomic rules; **6** = the owner's fridge and tall-unit decisions; **Owner** = the owner's later requests (the 1W bench); **Shell / Walls** = the building is untouched.

## All checks

| # | Status | Source | Check | Measured | Note |
|---|---|---|---|---|---|
| 1 | **PASS** | Shell | Shell geometry identical to base-shell.glb (byte compare of every shell mesh) | 11 shell meshes compared |  |
| 2 | **PASS** | Shell | kitchen-design.usdz contains base-shell.usda unchanged and references it | sha256 f874a2eeb0b8 = original f874a2eeb0b8; root layer kitchen-design.usda |  |
| 3 | **PASS** | Rule 1 | Sink centred on the water point (w 2.15 ± 0.05) | bowl centre w 2.150; bowl w 1.78-2.52 |  |
| 4 | **PASS** | Rule 1 | Hob centred on the gas point (d 1.80 ASSUMED, ± 0.05) | hob centre d 1.800 | the gas point's position along the wall is assumption A1 (valid band ≈ d 1.70-2.20) |
| 5 | **PASS** | Rule 1 | Hood centred on the gas point (± 0.05) | hood centre d 1.800 |  |
| 6 | **PASS** | 5.2 | Hood at least as wide as the hob | hood 1.00 vs hob 0.75 (75 cm, 5 burners) |  |
| 7 | **PASS** | 5.2 | Hood 0.65-0.75 above the gas hob | 0.70 m (underside 1.61) |  |
| 8 | **PASS** | Rule 1 | Duct reaches the existing duct hole (wall face, centre z 2.50, on the gas axis) | duct d 1.80, at the wall w 0.000, z 2.44-2.56; Ø 0.125 for the 11-14 cm hole | hole diameter/position along the wall: A2 (measure before ordering) |
| 9 | **PASS** | Rule 5 | Nothing stands above the 2.35 line (hood/duct and lights excepted) | highest: tall_hall_wall_01 at 2.350 |  |
| 10 | **PASS** | Rule 5 | Corner tall unit, heater unit, fridge-housing panels and wall cupboards stop at 2.35 | 2.350 |  |
| 11 | **PASS** | Rule 7 | Hood/duct top stays below every beam (no beam over the hob: none along old wall 2) | hood top 2.70; nearest beam B4 is 2.6 m away (d 4.91), bottom ≥ 2.78 |  |
| 12 | **PASS** | Rule 7 | Light line along B4 hangs below the beam and is not fixed to it | line z 2.71-2.75 (B4 worst bottom 2.78), d 5.120-5.170 beside B4's face d 5.11; rods to the slab 0.031 clear of the beam |  |
| 13 | **PASS** | Rule 7 | No object or light enters a beam (B4 at worst-case 2.78, B2, B6) | none |  |
| 14 | **PASS** | Walls | No object cuts into a wall (duct into its existing hole excepted) | none |  |
| 15 | **PASS** | Walls | Window openings clear (nothing built into or standing in front of the glass) | clear |  |
| 16 | **NOTE** | Walls | Loose herb trough on the big-window sill | 10 loose planter parts stand on the sill inside the reveal (removable, below 1.09) | Tile 1 lines the slot-window reveal as a finish |
| 17 | **PASS** | 5.2 | Worktop 0.90-0.92; worktop and upstand stay under the 1.00 sills | worktops [0.91], upstands to 0.99 |  |
| 18 | **PASS** | Rule 6 | Nothing in the 1.50-2.35 band over the big window or the hood | clear | owner's reading: 'the window' = the big window |
| 19 | **PASS** | Rule 6 | Wall cupboards inside 1.50-2.35, 0.35 deep, on the window wall, the hall wall's sink run and the end-wall counter only (owner, 2026-11-20); none over the fridges | window wall d 0.350-6.925 (big window and hood left clear); hall wall w 0.00-3.00; end wall w 1.57-2.37; bottom 1.510, top 2.350; over the fridges: nothing | Rule 6 allowed the window wall only; the owner asked on 2026-11-20 for cupboards over the sink, round to the hood and one small cupboard beside the fridges |
| 20 | **NOTE** | Rule 6 | Wall cupboards over the slot window (owner's decision) | slot window d 5.725-6.925 under cupboards 04-05; lit glass cupboard 03 beside them |  |
| 21 | **PASS** | Rule 3 | Island free-standing, clear on all four sides (≥ 0.90), never a peninsula | hob side 1.20, sink side 1.22, fridge side 1.41, seat side 1.96 |  |
| 22 | **PASS** | 5.2 | Cooking aisle, hob side 1.05-1.20 | 1.20 |  |
| 23 | **PASS** | 5.2 | Sink-side aisle ≥ 1.20 (dishwasher door opens into it) | 1.22 |  |
| 24 | **PASS** | 5.2 | Aisle between the island and the fridges ≥ 1.20 (fridge doors open into it) | 1.41 to the F1/F2 door fronts |  |
| 25 | **PASS** | 5.2 | Seat side ≥ 0.90 (to the 1W bench) | 1.96 from the slab edge to the bench top; 1.60 behind the stools |  |
| 26 | **PASS** | Owner | Small bench sofa at the 1W spot (owner's photo: built-in, storage below, loose cushions) | centre d 2.70, 1.62 long × 0.57 deep, seat 0.47; between door H's swing (to d 1.59) and door 4's (from d 4.04) |  |
| 27 | **PASS** | 5.2 | Every other walkway ≥ 0.90 | window-wall run–island 1.20; hall-wall run–island 1.22; end-wall run (corner unit, counter, fridges)–island 1.41; hall-wall run–1W bench 1.90; door H passage beside the heater unit 1.95 | runs that touch (window-wall run with the corner unit, window-wall run with the hall-wall run) have no gap between them |
| 28 | **PASS** | 5.2 | Stools at 60 cm each | 5 stools, spacing 0.62 |  |
| 29 | **PASS** | 5.2 | Knee overhang 0.30-0.40 | 0.348 (slab edge w 3.02, fluted face w 2.672) |  |
| 30 | **PASS** | 5.2 | Stools out of the cooking aisles (all on the seat side) | yes |  |
| 31 | **PASS** | Rule 2 | Door H opening and its 1.29 m swing zone clear (opens fully either hand) | clear | door leaves are not drawn (A4) |
| 32 | **PASS** | Rule 2 | Door 4 opening and its 1.21 m swing zone clear (opens fully either hand) | clear |  |
| 33 | **PASS** | 5.2 | Door 4 → door H walkway: 0.90 m band clear | clear | band w 3.99-5.37; nearest stool edge w 3.38 |
| 34 | **PASS** | Rule 8 | Everything inside the kitchen walls; nothing projects into the passage | none |  |
| 35 | **PASS** | 5.2 | Work triangle legs 1.2-2.7 (daily fridge = the island's fridge drawers, owner's choice) | sink-hob 1.93, hob-fridge 1.32, fridge-sink 1.67 | measured between the front centres |
| 36 | **PASS** | 5.2 | Work triangle total 4.0-7.9 | 4.92 |  |
| 37 | **PASS** | 5.2 | The door 4 → door H path crosses no leg of the triangle | triangle reaches w 2.15; the path's nearest point is w 4.44 (bending in front of the bench) |  |
| 38 | **NOTE** | 6 | Far-end fridges (weekly store) to the triangle | F1 front to hob 5.16, to sink 5.90 | outside the triangle by the owner's choice |
| 39 | **PASS** | 5.2 | Hob landing ≥ 0.40 on both sides | 0.80 (to the corner) / 0.54 (to the window; the worktop runs on under it) |  |
| 40 | **PASS** | 5.2 | Sink landing ≥ 0.60 one side and ≥ 0.45 the other | 1.16 / 0.48 |  |
| 41 | **PASS** | 5.2 | Landing ≥ 0.40 beside the fridges and ovens | island fridge drawers: the slab above them; F1: 1.12 end-wall worktop on its handle side; oven under the hob: 0.54; microwave drawer E01: the end worktop over it |  |
| 42 | **NOTE** | 5.2 | F2 landing | F2 shares F1's end worktop (1.12) one door away; island end 1.38 across the aisle | conflict C7 of the audit: accepted with the owner's fridge position |
| 43 | **PASS** | 5.2 | Dishwasher next to the sink | dishwasher 02 and sink base 03 share an edge (w 1.70) |  |
| 44 | **PASS** | 5.2 | Bin pull-out beside the sink | bin 04 and sink base 03 share an edge (w 2.60) |  |
| 45 | **PASS** | 5.2 | No front hits a fixed object as it opens (doors swing to 90°, the corner door to 125°, drawers pull 0.55) | 37 fronts tested |  |
| 46 | **PASS** | 5.2 | No appliance or tall-unit door hits another front when both are open | 11 appliance/tall fronts, 35 fronts in all, open together: no overlap |  |
| 47 | **NOTE** | 5.2 | Fronts whose swing paths cross (each still opens fully when the other is shut) | W12 door (hinge at d 6.325) / Corner unit lower leaf (hinge d 6.94, w 0.67, opens 125°) | normal at an inside corner |
| 48 | **PASS** | 6 | F1 door opens past 90° (housing panels stop behind the door's rear face) | door rear face d 6.558, panel fronts d 6.560 |  |
| 49 | **PASS** | 6 | F1 ventilation: rear ≥ 0.05, sides ≥ 0.03, top ≥ 0.10 | rear 0.050, sides 0.030, top 1.45 (open to the ceiling: no cupboard over the fridges (owner)) | fridge sizes ASSUMED (F1 70×72×175, F2 75×75×185) until the models are known; manufacturer's figures win |
| 50 | **PASS** | 6 | F2 door opens past 90° (housing panels stop behind the door's rear face) | door rear face d 6.528, panel fronts d 6.560 |  |
| 51 | **PASS** | 6 | F2 ventilation: rear ≥ 0.05, sides ≥ 0.03, top ≥ 0.10 | rear 0.050, sides 0.030, top 1.35 (open to the ceiling: no cupboard over the fridges (owner)) | fridge sizes ASSUMED (F1 70×72×175, F2 75×75×185) until the models are known; manufacturer's figures win |
| 52 | **PASS** | 6 | Fridge door swings stay in the kitchen and clear of the island | F1 swing to d 5.79, F2 to d 5.71; island end d 5.08 |  |
| 53 | **PASS** | 6 | Fridges at the far end on the right; tall unit in the far-left corner, clear of the slot window (owner, 2026-11-20) | corner unit d 6.940-7.26 (slot window ends d 6.925), w 0.00-0.96; F1 w 2.42-3.12, F2 w 3.20-3.95 | the brief kept the tall unit out of w 0-0.60 because a 0.60 unit there would stand in front of the slot window; the triangular unit's window-wall side is only 0.32 |
| 54 | **PASS** | 5.2 | Standard modules: widths 300-900, bases 560-600 deep, wall units 300-370 deep | 30 carcasses + island modules [0.6, 0.9, 0.9, 0.6] + the triangular corner unit (special); base depth 0.60 incl. front, wall units 0.35; fillers 10-70 mm |  |
| 55 | **PASS** | Rule 4 | No small room inside the kitchen; not closed in by cabinets on all sides | three walls fitted, the seat side and both doors open; nothing stands free beside door H; the 0.47 high bench at 1W is furniture-height and leaves the door 4 to door H walk 0.90 clear |  |
| 56 | **NOTE** | Rule 2 | Door H screen: the hob is NOT hidden from guests in the big hall (eye 1.60): the owner removed the lantern screen (1Z) on 2026-11-20 | 719 of 939 sight lines entering through door H reach the hob; 719 reach a pot 18 cm above it | owner's decision; a slim fin beside door H would hide it again (offered, not built) |
| 57 | **PASS** | Rule 2 | Door H screen: the sink is hidden from guests in the big hall (eye 1.60) | 0 of 152 sight lines entering through door H reach the sink; 0 reach a pot 18 cm above it | ray-cast against the real meshes; the heater unit (w 3.00-3.60, to 2.35) stands between door H and the sink |

## What the NOTE lines mean

A NOTE is not a failure. It records something the rules allow but a builder should know: the loose herb trough on the big-window sill, the cupboards over the slot window (the owner's decision), the far-end fridges sitting outside the triangle (the owner's choice), F2 sharing F1's landing, and two fronts at an inside corner whose swings cross (each opens fully while the other is shut).

## The shell inside the model files

- `kitchen-design.glb`: every shell mesh is compared byte for byte with `base-shell.glb` (check above). The kitchen sits beside it under its own `KITCHEN_design` node.
- `kitchen-design.usdz` (5.4 MB, 7 files, stored and 64-byte aligned): the root layer `kitchen-design.usda` references the owner's `base-shell.usda` as `/NorthLantern/Home` and the new kitchen as `/NorthLantern/Kitchen`. The shell file is copied out of `base-shell.usdz` unchanged: SHA-256 `f874a2eeb0b8eee1…` in the package = `f874a2eeb0b8eee1…` in the original; all 11 shell meshes compose with identical points. 425 kitchen meshes; Y up, metres. Pixar's 30 UsdValidation validators (usd-core, including the usdz package checks): 0 errors, 0 warnings. Script: `tools/export_usdz.py`; proof: `tools/_build/usdz_proof.json`.

## Open assumptions

- **Gas point position (A1)**: the gas point is drawn at d 1.80 on the window wall. The hob, hood, shelves and duct follow it. The design stays valid for a gas point anywhere in about d 1.70-2.20: the hob/oven module (0.90), the shelf stack and the wall cupboard beside the hood move with it.
- **Duct (A2)**: a Ø 125 duct is drawn for the 11-14 cm hole. Choose a hood whose outlet matches the hole; measure the hole before ordering.
- **Fridge sizes (Brief 2)**: F1 is drawn 70 × 72 × 175 and F2 75 × 75 × 185 (ASSUMED). The housing gives 5 cm behind, 3 cm at the sides and panels 10 cm higher than F2; above that the housing is open (no cupboard, owner), which also helps the fridges breathe. Once the models are chosen, the manufacturer's ventilation and hinge gaps win: move the mid panel to suit.
- **Corner unit (owner)**: triangular, its point in the corner, one door on the diagonal. The slot window (to d 6.925) limits it to 320 on the window side and 990 on the end wall; the door is 453 wide in two leaves, hinged 50 mm proud of the window-run worktop so it folds back 125° on wide-angle hinges (the first version could not open past the stone, owner 2026-11-21). Its tip reaches w 1.123, so the end counter starts at w 1.25 and a 26 cm gap stays open above the plinth.
- **Fridge doors**: both are hinged on the right (lobby side) and open past 90° because the housing panels stand behind the door rear faces.
- **Work triangle (owner's choice C1-a)**: the island's 60 cm fridge drawers are the daily fridge. Legs: sink-hob 1.93, hob-fridge 1.32, fridge-sink 1.67, total 4.92. The two tall fridges at the end wall are the weekly store, outside the triangle by choice.
- **Water heater (W1, from the owner's video)**: an electric heater, ASSUMED up to 60 L (Ø 0.50 × 0.78 high at most), sits behind the upper door of the 0.60 tall unit on the hall wall (w 3.00-3.60). Both doors are hinged on the door-H side and the top has a vent slot. Confirm the heater model, its valve clearances and the electrician's isolator position.
- **Pipe chase (P1, read from the video)**: the hall wall's pipe chase is read at about w 3.3-3.5. A 50 mm service void behind the heater unit's back panel keeps it reachable. Confirm on site before the carcass is made.
- **1W bench (owner's photo)**: centred at d 2.70 on the sitting-room wall, 1.60 long, seat 0.47, walnut top, velvet seat cushion, two pairs of doors and two drawers below. It sits between door H's swing (to d 1.59) and door 4's (from d 4.04). Confirm the 1W position on the owner's plan matches this centre.
- **Slot window**: the wall cupboards pass in front of the slot window (sill 1.00, head 1.50). Their bottom (light rail 1.51) sits just above the window head, so the window still opens and lights the worktop.
- **Tile 1 size (T1)**: 60 × 120 is ASSUMED (owner chose the recommended option); book-matched faces are not confirmed with the supplier.
- **Door leaves (A4)**: doors 4 and H are drawn as openings with their full swing zones kept clear, so either hand works.
