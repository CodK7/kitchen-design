# Compliance report: final design

Model checked: `design/kitchen-design.glb`. Script: `design/tools/check_rules.py` (run `py check_rules.py`).
Result: **46 PASS · 0 FAIL · 3 NOTE**. Every value below is measured from the GLB itself.

Frame: d = along the window wall from the hall-side wall (0 → 7.26 at the end wall); w = out from the window wall; z = above the finished floor. All sizes in metres.

## HARD-RULES.md §3: rule by rule

| Rule | What it asks | How the design meets it | Checks |
|---|---|---|---|
| Rule 1 | Sink stays on the water point; hob and hood stay on the gas point. | Sink centred on the hall-wall water point; 90 cm gas hob and 106 cm canopy hood centred on the gas axis; duct rises straight into the existing hole. | PASS (4) |
| Rule 2 | Doors 4 and H keep their place; what stands beside H screens the hob and sink from the hall. | Both door openings and swing zones are empty. A Taupe fluted fin (w 4.20-4.26, to 2.35) stands beside door H next to the oven/larder column; sight lines from the hall were ray-cast through the door opening. | PASS (4) |
| Rule 3 | An island, never a peninsula. | Free-standing island d 1.82-5.10 × w 1.77-2.87, clear on all four sides. | PASS (1) |
| Rule 4 | No small room inside the kitchen, no walk-in pantry, not surrounded on all sides; comfortable. | Three walls fitted; the lobby/seat side and both doorways stay open. No enclosed pantry. (A layout judgement: the checker states it, it does not compute it.) | PASS (1) |
| Rule 5 | High storage for rarely used things only; nothing above 2.35; tall units stop at 2.35. | Every cabinet, panel, the fridge bridge and the tall units top out at 2.350. Only the hood/duct (to the hole, 2.70) and light fittings go higher. | PASS (1) |
| Rule 6 | Wall cupboards (1.50-2.35) only on the window wall, never over the window, hood or sink. | One wall-cupboard run on the window wall, d 5.39-7.26, 1.51-2.35. Nothing over the big window, the hood or the sink. Brief 2 reading: 'the window' = the big window, so the cupboards over the slot window are allowed (owner's request). | PASS + NOTE (3) |
| Rule 7 | Nothing cut into a beam; ducts and ceilings pass under it. | No object or light enters B4 (worst-case bottom 2.78), B2 or B6. The B4 light line hangs below the beam. | PASS (4) |
| Rule 8 | Nothing projects into the passage. | Every object lies inside the kitchen outline; the door 4 → door H band (0.90 wide) is clear. | PASS (1) |

## All checks

| # | Status | Source | Check | Measured | Note |
|---|---|---|---|---|---|
| 1 | **PASS** | Shell | Shell geometry identical to base-shell.glb (byte compare of every shell mesh) | 11 shell meshes compared |  |
| 2 | **PASS** | Rule 1 | Sink centred on the water point (w 2.15 ± 0.05) | sink centre w 2.150 |  |
| 3 | **PASS** | Rule 1 | Hob centred on the gas point (d 1.80 ASSUMED, ± 0.05) | hob centre d 1.800 | gas point position along the wall is assumption A1 |
| 4 | **PASS** | Rule 1 | Hood centred on the gas point (± 0.05) | hood centre d 1.800 |  |
| 5 | **PASS** | Brief 1 | Hood at least as wide as the hob | hood 1.06 vs hob 0.90 |  |
| 6 | **PASS** | Brief 1 | Hood 0.65-0.75 above the hob | 0.71 m |  |
| 7 | **PASS** | Rule 1 | Duct reaches the duct hole (wall face, centre z 2.50, on the gas axis) | duct d 1.80, w 0.000, z 2.43-2.57; Ø 0.14 duct for an 11-14 cm hole (A2) |  |
| 8 | **PASS** | Rule 5 | Nothing above the 2.35 line (hood/duct and lights excepted) | highest object tall_end_wall_fridge_bridge at 2.350 | wall tiles behind the hood run to the 2.70 window-head line (a finish, not an object) |
| 9 | **PASS** | Brief 2 | Tall unit, fridge surround and top bridge stop at 2.35 | 2.350 |  |
| 10 | **PASS** | Rule 7 | Hood/duct top below the lowest nearby beam | 2.70 (B4 worst-case bottom 2.78) |  |
| 11 | **PASS** | Rule 7 | Lights stay below the beams (B4 light line under its worst-case bottom 2.78) | B4 line top 2.775; ceiling fixtures to 3.20 on the slab, none on a beam |  |
| 12 | **PASS** | Rule 7 | No object enters a beam (B4 at 2.78, B2, B6) | none |  |
| 13 | **PASS** | Rule 7 | No light fitted on or into a beam | none |  |
| 14 | **PASS** | Walls | No object cuts into a wall (duct into its hole excepted) | none |  |
| 15 | **PASS** | Walls | Window openings clear (herb pots on the sill excepted) | clear |  |
| 16 | **PASS** | Rule 6 | Nothing over the big window, the hood or the sink in the 1.50-2.35 band | clear | R6 reading (Brief 2): 'the window' = the big window |
| 17 | **PASS** | Rule 6 | Wall cupboards only on the window wall, inside 1.50-2.35 | run d 5.390-7.260, bottom 1.510, top 2.350, depth 0.35 |  |
| 18 | **NOTE** | Rule 6 | Wall cupboards over the slot window (owner's wish, Brief 2) | slot window d 5.725-6.925 under the run; doors span the window exactly | allowed by the R6 reading recorded in 02-owner-updates/update-audit.md |
| 19 | **PASS** | Rule 3 | Island free-standing, clear on all four sides (≥ 0.90) | hob side 1.15, hall side 1.20, fridge side 1.39, seat side 2.68 |  |
| 20 | **PASS** | Brief 1 | Cooking aisle, hob side 1.05-1.20 | 1.15 |  |
| 21 | **PASS** | Brief 1 | Aisle where the dishwasher opens ≥ 1.20 | 1.20 |  |
| 22 | **PASS** | Brief 2 | Aisle between island and fridges ≥ 1.20 (fridge doors open into it) | 1.39 to the F1/F2 door fronts |  |
| 23 | **PASS** | Brief 1 | Seat side to the lobby wall / passage ≥ 0.90 | 2.68 from the overhang edge |  |
| 24 | **PASS** | Brief 1 | Stools 60 cm each | 5 stools, spacing 0.60 |  |
| 25 | **PASS** | Brief 1 | Knee overhang 0.30-0.40 | 0.35 |  |
| 26 | **PASS** | Brief 1 | Stools outside the cooking aisles | yes |  |
| 27 | **PASS** | Rule 2 | Door H opening and its 1.29 m swing zone clear | clear |  |
| 28 | **PASS** | Rule 2 | Door 4 opening and its 1.21 m swing zone clear | clear |  |
| 29 | **PASS** | Brief 1 | Door 4 → door H path: 0.90 m band clear | clear |  |
| 30 | **PASS** | Rule 8 | Everything inside the kitchen walls; nothing projects into the passage | none |  |
| 31 | **PASS** | Brief 1 | Work triangle legs 1.20-2.70 each (daily fridge = under-counter, owner's answer C1-a) | sink-hob 1.96, hob-fridge 1.25, fridge-sink 1.21 |  |
| 32 | **PASS** | Brief 1 | Work triangle total 4.0-7.9 | 4.42 |  |
| 33 | **PASS** | Brief 1 | Traffic path door 4 → door H does not cross the triangle | triangle reaches w 2.15; path at w ≈ 4.9 |  |
| 34 | **NOTE** | Brief 2 | Far-end fridges (bulk store) to sink / hob | F1 to hob 5.17, to sink 5.92 | outside the triangle by the owner's choice C1-a |
| 35 | **PASS** | Brief 1 | Hob landing ≥ 0.40 both sides | 0.73 / 0.46 (worktop runs on under the window) |  |
| 36 | **PASS** | Brief 1 | Sink landing ≥ 0.60 one side and ≥ 0.45 the other | 1.15 / 0.67 |  |
| 37 | **PASS** | Brief 1 | Fridge landing ≥ 0.40 (handle side) | F1: 1.15 end-wall worktop on its handle side; under-counter fridge: worktop over it; oven: 0.67 beside the tall column |  |
| 38 | **PASS** | Brief 1 | Dishwasher next to the sink | units share an edge |  |
| 39 | **PASS** | Brief 1 | Bin beside the sink | units share an edge |  |
| 40 | **PASS** | Brief 1 / 2 | Appliance and tall-unit doors open to 90° without clashing | no clashes: dishwasher (drop-down), oven (drop-down), under-counter fridge, end-wall tall unit, F1 door, F2 door |  |
| 41 | **PASS** | Brief 2 | F1 door opens past 90° (surround behind the door's rear face) | door rear face d 6.550, surround front d 6.550 |  |
| 42 | **PASS** | Brief 2 | F1 ventilation: rear ≥ 0.05, sides ≥ 0.03, top ≥ 0.10 (manufacturer's figures win) | rear 0.050, side 0.030, top 0.20 | fridge sizes ASSUMED until the models are known |
| 43 | **PASS** | Brief 2 | F2 door opens past 90° (surround behind the door's rear face) | door rear face d 6.520, surround front d 6.550 |  |
| 44 | **PASS** | Brief 2 | F2 ventilation: rear ≥ 0.05, sides ≥ 0.03, top ≥ 0.10 (manufacturer's figures win) | rear 0.050, side 0.030, top 0.10 | fridge sizes ASSUMED until the models are known |
| 45 | **PASS** | Brief 2 | Fridge door swings stay inside the kitchen and clear of the island | F1 swing to d 5.79, F2 to d 5.71; island end d 5.10 |  |
| 46 | **NOTE** | Brief 2 | F2 at 135° (crisper drawers out) | F1 and F2 cannot both stand at 135° at once; F2 needs ≈ 10 cm hinge-side gap for 135° on many models (5 cm drawn): check the manual |  |
| 47 | **PASS** | Rule 4 | No small room inside the kitchen; not surrounded on all sides | three walls fitted, the seat side and both door sides open; no enclosed pantry or walk-in | fitted walls ≈ 3 of 4 |
| 48 | **PASS** | Rule 2 | Door H screen: hob hidden from guests in the hall (eye 1.60) | 0 of 1927 sight lines entering through door H reach the hob; 0 reach a pot 18 cm above it |  |
| 49 | **PASS** | Rule 2 | Door H screen: sink hidden from guests in the hall (eye 1.60) | 0 of 1122 sight lines entering through door H reach the sink; 0 reach a pot 18 cm above it |  |

## Notes and open assumptions

- **Gas point position (A1)**: the gas point is drawn at d 1.80 on the window wall. The hob, hood and duct follow it. If the site position differs, the hob/hood module (03_hob, 0.90 wide) moves with it; the run has 0.73 / 0.46 of landing either side.
- **Duct diameter (A2)**: a Ø 14 cm duct is drawn for the 11-14 cm hole. Choose a hood whose outlet matches the hole.
- **Fridge sizes (Brief 2)**: F1 is drawn 70 × 72 × 175 and F2 75 × 75 × 185 (ASSUMED). The surround is built around these with 5 cm behind, 3 cm at the sides and 10-20 cm on top. Once the models are chosen, the manufacturer's ventilation and hinge gaps take priority: move the mid panel (w 3.15-3.17) or the bridge to suit.
- **Fridge doors**: both open past 90° because the surround panels sit behind the door rear faces. F1 opened past about 135° covers F2's door, so the two cannot stand fully open at once.
- **Far-end fridges and the work triangle**: by the owner's answer C1-a, a 60 cm under-counter fridge by the sink is the daily fridge and makes the triangle (total 4.42). The two tall fridges at the end wall are bulk storage, 5-6 m from the hob and sink.
- **Slot window**: the wall cupboards pass in front of the slot window (sill 1.00, head 1.50). Their bottom (light rail 1.51) sits just above the window head, so the window still opens and lights the worktop.
- **Tile 1 size**: 60 × 120 is ASSUMED (owner chose the recommended option); book-matched faces are not confirmed with the supplier.
- **Door H screen**: tested from eye height 1.60 through the door H opening, aimed at the hob and sink surfaces and at a pot 18 cm above them. No sight line reaches either one.
