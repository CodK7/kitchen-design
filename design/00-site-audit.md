# 00 · Site audit: the kitchen shell

Everything the design is built on: what the rules, the plan and the 3D model each say, and where they disagree.
Source tags: **R** = `HARD-RULES.md`, **P** = `base-shell-plan.pdf/.png`, **M** = `base-shell.glb` (parsed with `tools/split_shell.py`, checked with `tools/ksite.py`).
Units: metres. Heights above the finished kitchen floor.

## 1. The coordinate frame used in every design file

| Axis | Meaning | Zero | Positive direction |
|---|---|---|---|
| **d** | along the window wall | hall-side wall face | towards the end wall (old storage), about east |
| **w** | out from the window wall | window (parking) wall face | towards the corridor / sitting room, about south |
| **z** | height | finished kitchen floor | up; ceiling 3.20 |

This is how `HARD-RULES.md` measures (B4 "d 4.91-5.11"; window "2.71-4.21 m from the hall-side corner"; sink "2.15 m out from the window wall").

GLB conversion (glTF is Y-up, exported by Blender): `d = 1.92 - x`, `w = 6.37 - z_gltf`, `height = y_gltf`.
The window wall faces N 10° E, so −w is about north.

The GLB has no per-object names: it has 11 nodes named by material (`wall`, `newwall`, `beam`, `col`, `glass`, `kitchen`, `dining`, `wet`, `outside`, `stair`, `ctx`). I split each one into its separate boxes and identified them by position (full list: `tools/split_shell.py base-shell.glb`).

| GLB node | What it is (kitchen-relevant parts) |
|---|---|
| `wall` | existing walls: window wall with both window openings, hall-side wall, end wall, lobby wall, door-4 wall, door-H wall, sitting-room wall |
| `newwall` | new infill: part of the old window arch (d 2.03-2.71, z 1.00-2.70), old fan window over the sink (w 1.55-2.75), old sliding door in the sitting-room wall |
| `beam` | 35 beam boxes, B4 and the beams buried in the walls |
| `glass` | the two kitchen windows (glass 10.5-13.5 cm behind the inner face) and the big-hall glazing |
| `kitchen` / `dining` | floor slabs, top at z 0 |
| `col` | columns, all in the big hall; **none in the kitchen** |

## 2. Dimensions the design is built around

| Item | Value | Source | Note |
|---|---|---|---|
| Kitchen overall | **7.26 × 5.55** | R, P, M | M: hall face x 1.92, end face x −5.34; window face Y −6.37, corridor face Y −0.82 |
| Kitchen floor area | 36.8 m² | M | L-shaped: the corner d 5.25-7.26 × w 4.02-5.55 is the lobby, not kitchen |
| Main block | d 0-7.26 × w 0-4.02 (to 4.19 east of d 5.37) | M | |
| Corridor strip (old corridor) | d 0.30-5.25 × w 4.19-5.55 (1.29-1.36 wide) | M, P | "ends 0.30 m short of the kitchen's front" (P) is right: door-H wall at d 0.30 |
| Old wall 2 line (demolished) | w ≈ 4.04-4.27 | P | no beam over it (R, N-96); M agrees |
| Ceiling | 3.20 | R, M | no lowered ceiling |
| Walls | 0.24 | R, M | |
| **Big window** | d 2.71-4.21 (1.50), sill 1.00, head 2.70 | R, M | inner reveal 10.5 cm deep |
| **Slot window** | d 5.725-6.925 (1.20), sill 1.00, head 1.50 | R (size), M (position) | 0.335 from the end wall |
| Window infill | d 2.03-2.71, z 1.00-2.70 | M | new wall; the old arch was d 2.03-4.21 |
| **Door 4** | plane d 5.25, w 4.34-5.55 (1.21), head 2.12 | R, P, M | from the passage/lobby, opens onto the corridor strip |
| **Door H** | plane d 0.30 (outer face d 0.06), w 4.26-5.55 (1.29), head **2.35** | P, M | to the big hall; its head is exactly the 2.35 line |
| Door H south jamb | block d −0.12..0.30 × w 4.19-4.26 | M | the screen must stand at w ≤ 4.19 here |
| Hall-side wall face | d = 0, from w 0 to 4.19 | M | sealed fan window (infill) w 1.55-2.75, centre 2.15 |
| End wall face | d = 7.26, w 0-4.02 | M | |
| Lobby wall face (passage side) | w = 4.02, d 5.37-7.26 | M | behind it: lobby, stair hall, passage |
| Sitting-room wall face | w = 5.55, d 0.30-5.25 | M | sealed sliding door d 0.50-3.01 (new wall) |

## 3. Fixed points

| Point | Position | Source | Status |
|---|---|---|---|
| **Sink water point** | hall-side wall (d 0), **w 2.15**; supplies z 1.12, 15 cm apart (w 2.075 / 2.225); drain z 0.60 | R | w 2.15 read as the **centre** of the pair. The sealed fan window above the old sink is centred at w 2.15 (M), which supports that. |
| **Gas point** | window wall (w 0), z ≈ 0.52 | R | **position along the wall (d) is not in any file.** See A1 below. |
| **Hood duct hole** | above the gas point, centre z 2.50, Ø 11-14 cm (taped) | R | not modelled in the GLB; d is unknown, same as the gas point |
| **B4** | d 4.91-5.11, w 0 to 4.14, bottom 2.78-2.90 (M: 2.85) | R (taped position), M | crosses the main block from the window wall to the old wall-2 line. Design uses 2.78 as the worst case. |
| B2 over the corridor | d 4.98-5.18, w 4.14-5.67, bottom ≈ 2.95 | M (estimate) | continues the B4 line across the corridor, 7 cm offset, right beside door 4 |
| B6 stub | d 5.08-5.37, w 4.04-4.24, bottom ≈ 2.75 | M (estimate) | end of the lobby-wall beam, hangs free for 29 cm |
| Beams in the wall lines | window wall 2.85 (2.95 west of d 5.08), hall wall 2.85, end wall 2.85, sitting-room wall 2.75, lobby wall 2.75, door-H wall 2.95 | M (estimates) | all sit inside the 24 cm walls, faces 2 cm behind the plaster; they do not project into the room |
| Columns | none in the kitchen | M | |
| Lowest beam inside the room | 2.75 (B6 stub, estimate); B4 2.78 worst case | M, R | the design keeps everything at or below 2.70 (hood canopy top) and lights hang below the beams |

## 4. Design limits read from the rules

| Rule | Value used in design and in `check_rules.py` |
|---|---|
| Top line | nothing above **2.35** except the hood/duct (≤ 2.70) and light fittings (below beams) |
| Wall cupboards | 1.50-2.35, **window wall only**, never over the big window, the slot window, the hood or the sink |
| Worktops under windows | worktop 0.91 + stone upstand stays under the 1.00 sill |
| Island | free-standing, ≥ 0.90 clear on all four sides (≥ 1.05 on cooking sides) |
| Passage side | nothing beyond the door-4 plane (d 5.25) or the lobby wall (w 4.02); door-4 opening kept fully clear |
| Door H | its 1.29 opening and a 1.29 m swing zone inside (d 0.30-1.59, w 4.26-5.55) stay clear; the screen stands south of w 4.19 |
| Line of sight | from anywhere in the big hall at eye height 1.60, through door H, the hob and the sink must be hidden |

## 5. Missing or unclear: please confirm

| # | Item | What I did | Effect if different |
|---|---|---|---|
| **A1** | **Gas point d (along the window wall)**: not in the rules, plan or model | **Assumed d = 1.80** (1.80 m from the hall-side wall face): the middle of the usable solid pier between the corner and the big window. The hob and hood are one block that slides along the wall. | Between d 1.78 and 2.15 nothing changes. Below d 1.78 the fridge-to-hob leg of the work triangle drops under 1.20 m. Above about 2.15 the hood gets too close to the big window. **Please measure the gas point and duct hole centre from the hall-side wall face.** |
| A2 | Duct hole diameter 11-14 cm | Hood chosen for a Ø125 mm outlet | If the hole is only 11 cm, the hood must run on Ø100 mm, which is noisier and weaker. Enlarging the hole would change the building, so I have not. |
| A3 | Sink: is w 2.15 the centre of the two supplies? | Yes (centre). Drain assumed at the same w. | If 2.15 is measured to one supply, the true centre is 7.5 cm to one side and the sink cabinet shifts 7.5 cm with it. Nothing else changes. |
| A4 | Door leaves for door 4 and door H (removed from the pack) | Both swing zones kept clear inside the kitchen | None, but please say if either is a sliding or pocket door: that frees floor. |
| A5 | "Nothing over the window" (rule 6) vs the plan note "slot … under its cupboards" (N-53) | Took the stricter reading: **no wall cupboards over either window** | If cupboards over the slot window are wanted (as N-53 suggests), the west bay gains 1.20 m of wall cupboard. **Superseded by Brief 2:** the owner wants cupboards over the slot window; Rule 6 is now read as the big window (see 02-owner-updates/update-audit.md, R6). |
| A6 | Wall cupboards on walls other than the window wall | None (rule 6 allows them only on the window wall); tall units 0.10-2.35 are used elsewhere | |
| A7 | Window type (inward tilt-and-turn sash?) | Nothing tall stands on the worktop under either window | If the sashes open inward, the 9 cm upstand is clear of the sash; keep taps and decor off that strip. |
| A8 | Beam bottoms are not taped (only B4's position is) | All design stays ≤ 2.70; pendants and the B4 light line are fixed to the ceiling slab or under the beam soffit, never into a beam | |
| A9 | Electrical and lighting points | Not in the files. The design proposes them. | |
| A10 | Floor build-up | z 0 = finished floor, same level as the sitting room (M) | |

## 6. What the site says about the design

- **B4 + B2 make one line across the whole room at d ≈ 5.0**, right where you step in through door 4. It splits the room into the **main bay** (d 0-4.91, with the big window, the sink and the gas point) and the **west bay** (d 5.11-7.26, the old storage, with the slot window). It is the natural place for a threshold and a line of light.
- **Door H's head is exactly at 2.35**, so the 2.35 top line of the cupboards can run around the room as one level.
- **The window-wall infill (d 2.03-2.71)** gives solid wall right beside the big window, where the hood is most likely meant to go ("window … over the worktop past the hood", N-50).
- **Light:** one 1.50 × 1.70 window and one slot facing N 10° E. All day the light is soft, cool and even, with no sun from October to February. The room is 7.26 m long with only 2.7 m² of glass, so the west bay is dim. Warm surfaces, reflected light and layered artificial light have to do the work.
- **Sight line through door H:** the opening is 1.29 m wide and almost in line with the hall-side wall. Rays reaching the hob have to drop steeply south and cross the line w = 4.19 within about 0.85 m of the hall-side wall. A tall element running from the hall-side wall to d ≈ 1.25 along w ≈ 4.19 therefore hides the hob and sink from every point in the hall. The checker tests this with a dense grid of guest positions.
- **Work triangle.** The sink is fixed at w 2.15 on the hall wall and the hob near the corner of the window wall. With those two fixed, there is only one place for a full-height fridge where every leg is 1.20-2.70 m: a 60 cm column on the hall-side wall right at the elbow of the L (w 0.62-1.22). Anywhere near door H the fridge is about 3.0 m from the hob. All three concepts use the elbow column.
