# Step 0 audit: what this design is built on

Date: 2026-11-20. Sources read in full: `CLAUDE-DESIGN-BRIEF.md`, `HARD-RULES.md`, `design/00-site-audit.md`, `design/02-owner-updates/update-audit.md`. Images looked at: references 01–06, `base-shell-plan.png`, `base-shell-cutaway.png`, `base-shell-with-beams.png`, `update-placement.png`. Shell parsed from `base-shell.glb` (nodes `wall`, `newwall`, `beam`, `glass`, `kitchen` … under `Home`) with copies of `ksite.py` / `split_shell.py` in `claude-design/tools/`.

Frame used everywhere: **d** along the window wall from the hall-side wall face (0 → 7.26), **w** out from the window wall face (0 → 5.55), **z** height. GLB: `d = 1.92 − x`, `w = 6.37 − z_gltf`, `z = y_gltf` (det −1, winding reversed).

## 1. Facts I design around (checked against the model)

| Item | Value | Check |
|---|---|---|
| Room | 7.26 × 5.55, L-shaped, ≈ 36.8 m²; lobby corner d 5.25–7.26 × w 4.02–5.55 is not kitchen | model: hall face x 1.92, end face x −5.34, window face z 6.37, corridor face z 0.82 ✔ |
| Ceiling / walls | 3.20 / 0.24; no columns, no lowered ceiling | ✔ |
| Big window | d 2.71–4.21, sill 1.00, head 2.70, glass 10.5–13.5 cm behind the face | ✔ |
| Infill beside it | d 2.03–2.71, z 1.00–2.70 (new wall) | ✔ |
| Slot window | d 5.725–6.925, sill 1.00, head 1.50 | ✔ |
| Door 4 | plane d 5.25, w 4.34–5.55, head 2.12; clear zone d 4.04–5.25 × w 4.34–5.55 | ✔ |
| Door H | plane d 0.30, w 4.26–5.55, head **2.35**; jamb d −0.12–0.30 × w 4.19–4.26; clear zone d 0.30–1.59 × w 4.26–5.55 | ✔ |
| Path | door 4 → door H, a 0.90 band around w ≈ 4.9 (old corridor strip d 0.30–5.25 × w 4.19–5.55) | ✔ |
| Sink water point | hall wall d 0, **w 2.15**; supplies z 1.12 (15 cm apart), drain z 0.60; sealed fan window w 1.55–2.75 above | ✔ |
| Gas point | window wall, z ≈ 0.52, **d unknown** → A1 | – |
| Duct hole | above the gas point, centre z 2.50, Ø 11–14 cm → A2 | – |
| B4 | d 4.91–5.11, w 0–4.14, bottom 2.78–2.90 (model 2.85); **design to 2.78** | ✔ |
| B2 / B6 | B2 d 4.98–5.18 × w 4.14–5.67, ≈ 2.95 (estimate); B6 stub d 5.08–5.37 × w 4.04–4.24, ≈ 2.75 | ✔ |
| Lobby wall | w 4.02, d 5.37–7.26 | ✔ |
| Orientation | window wall faces N 10° E; no direct sun Oct–Feb; ≈ 2.7 m² glass | – |
| Old walls | B4 + B2 line at d ≈ 5.0 = old storage wall (wall 1); old wall-2 line at w ≈ 4.04–4.27 (no beam) | from the site audit |
| Sight line | guests' rays to the hob cross w ≈ 4.19 within ≈ 0.85 m of the hall wall; a tall element from the hall wall to d ≈ 1.25 along w ≈ 4.19 hides hob and sink | to ray-cast |

No disagreement between the brief, the plan and the model was found. HARD-RULES and the owner's tape measures win if one appears later.

## 2. Binding rules (HARD-RULES §3 and the brief)

1. Sink on its water point (± 5 cm); hob and hood on the gas point; hood exhausts through the hole.
2. Doors 4 and H stay; whatever stands beside H hides the hob and the sink from the big hall (eye 1.60, pot +0.18).
3. Island in the middle, never a peninsula.
4. No small room, no walk-in pantry, not surrounded; comfortable, never tight.
5. Nothing above 2.35 (tall units stop at 2.35); hood/duct and lights excepted, below the beams.
6. Wall cupboards 1.50–2.35 on the window wall only; nothing in that band over the big window, the hood or the sink.
7. Nothing cut into or hidden in a beam; anything passing a beam goes under it; lights mount below beams.
8. Nothing into the passage.

Ergonomics (binding): worktop 0.90–0.92 and under the 1.00 sill; aisles 1.05–1.20 cooking, ≥ 0.90 elsewhere, ≥ 1.20 where an appliance door opens or two pass; triangle legs 1.2–2.7, total 4.0–7.9, path not crossing; landing ≥ 0.40 both sides of the hob, sink 0.60 / 0.45, ≥ 0.40 beside fridge and oven; stools 0.60 each, overhang 0.30–0.40, out of cooking aisles; hood ≥ hob width, 0.65–0.75 above a gas hob; dishwasher and bin beside the sink; no door clashes; standard modules (300/400/450/500/600/800/900), bases 560–600 deep, wall units 300–370 deep.

## 3. Owner decisions I must meet

| Decision | What it fixes |
|---|---|
| Colours | Taupe `#8A715C` matt / super-matt (RAL Design 070 50 15, NCS ≈ S 5020-Y30R) and Cream `#E6D7C1` gloss (RAL 1013, NCS ≈ S 1010-Y20R) are the two main cabinet colours. Taupe must stay warm (chroma ≥ 14). No cold grey, chrome, black or pure white as main colours. |
| Colour check (mine) | Sampled image 01 again: Taupe panel #886E57–#8D735A (chroma ≈ 18, hue ≈ 68–70°, warm) and Cream panel #E1CFB8–#E1D1B8. The brief values are kept. The marble worktop in the same photo is warm white with soft beige-gold veins: I take it as the owner's worktop mood. |
| Fridges | Two free-standing top-freezer fridges side by side at the far end (end wall d 7.26), on the right (lobby-wall corner). ASSUMED ≈ 70 W × 72 D × 175 H and 75 W × 75 D × 185 H; 5 cm back, 3 cm sides, 10 cm top; doors ≥ 90°; landing on the handle side; a surround with a 2.35 top. |
| Tall unit | Far end, on the left near the window-wall corner, not in w 0–0.60; top 2.35. |
| Triangle | Owner chose C1-a: a small daily under-counter fridge (or drawers) near sink and hob carries the triangle; the big fridges are the bulk store. Any spot is allowed if every leg is 1.2–2.7. |
| Island | Long, free-standing, lengthwise along d, seating on one side, as long as the walkways allow, on a strong axis (window centre d 3.46, hood axis or B4). |
| Window wall | Owner's order facing the far end: cooker + hood, big window, cabinets, slot window under wall cupboards. Take image 05's framing: clean frame, worktop and splashback running round the slot window, warm under-cabinet light, lit glass display cabinets, a light line under B4. |
| Wall cupboards | Wanted over the slot window (allowed: "the window" in Rule 6 = the big window). Band stays clear over the big window, the hood and the sink. |
| Tiles | Only Tile 1 (white marble-look, warm gold veins, polished, **ASSUMED 60 × 120**, book-match unconfirmed) and Tile 2 (LYRA BEIGE travertine-look, matt, 60 × 120, Sohar Porcelain; R10 for floors). Show the choice and one alternative, the layout, joints, grout, quantities + 10 % and tile counts. |
| Previous designer | Their island, tile layout, fridge surround and cupboard layout are not binding. I start from a blank page and do not reuse their concepts (bone and rift oak, arched niche, alabaster globes, fluted fin, pill island, range cooker, dining table). |

## 4. Open assumptions (labelled in every file, easy to move)

| # | Unknown | Assumption in this design | How it is kept movable |
|---|---|---|---|
| A1 | Gas point position along the window wall | d = 1.80 (middle of the solid pier between the corner run and the big window) | Hob, oven, hood and duct are one block keyed to one number `GAS_D` in the build script; plan and elevations read it. Valid range about d 1.70–2.20 with this layout. |
| A2 | Duct hole diameter | Ø 125 mm duct (fits 11–14 cm) | Duct is drawn as 125 mm; a 100–150 mm adaptor covers the range. |
| A4 | Door leaves of door 4 and door H | Not drawn as fixed objects; both swing zones are kept completely clear | Zones are checked by code. |
| F1/F2 | Real fridge models, colour, hinge side | 70 × 72 × 175 and 75 × 75 × 185, both hinged on the right (lobby side), satin champagne-beige finish | Surround is built from the fridge sizes; changing them regenerates it. |
| T1 | Tile 1 size and book-match faces | 60 × 120, book-match only where A/B faces exist | Wall courses are 0.60 high so a 60 × 120 tile is never cut in height; drawings carry ASSUMED. |
| L1 | Real beam bottoms (B4 2.78–2.90, B2 ≈ 2.95, B6 ≈ 2.75) | Everything stops at 2.35; the only things above are the hood, the duct, pendants and a light profile under B4 kept below 2.76 | Light profile hangs on adjustable rods. |

## 5. Conflicts I see, and how I treat them

| # | Conflict | Treatment |
|---|---|---|
| C1 | Far-end fridges make the sink–hob–fridge triangle ≈ 13 m | Owner chose the under-counter fridge (C1-a). I put **fridge drawers in the island** facing the hob, not at the hall elbow: legs come out at about 1.9 / 1.3 / 1.8 m, and the hall run is freed for the dishwasher and bin on either side of the sink. The checker measures it. |
| C2 | Fridge-surround top over the fridges vs Rule 6 (wall cupboards only on the window wall) | Read as the top of a floor-standing tall housing (its panels stand on the floor and stop at 2.35), as the brief suggests. **No** cupboard or bridge is hung over the end-wall counter between the tall unit and the fridges: that space stays open. |
| C3 | Rule 6 and cupboards over the slot window | Owner's reading: allowed. Band clear over the big window (d 2.71–4.21), over the hood and over the sink (whole hall wall: wall cupboards only on the window wall anyway). |
| C4 | The hood must reach the duct hole at 2.50, above the 2.35 line | Hood and duct are exempt in the brief's checker. The hood mantel stops at 2.70, the big window's head, so it reads as part of the window wall's composition rather than a cupboard. |
| C5 | Island length vs. its axis | The dishwasher aisle fixes the hall end at d ≥ 1.82 (1.20 from the d 0.62 fronts). Centred on the big window's axis d 3.46 that gives d 1.82–5.10, and the far end lands on B4's far face. The longest possible (to d 5.26) would move it 8 cm off the axis; I keep the axis. |
| C6 | Slot-window cupboards bottom vs Tile 1 module | Cupboard bottom at 1.51: one 60 cm course of Tile 1 from the 0.91 worktop, no thin strips. 1 cm above the 1.50 window head (as in image 05). |
| C7 | Landing beside the second fridge (F2) | F2's handle side faces F1, so its landing is the end-wall counter shared with F1 and the island end across the aisle. Noted in the checker as NOTE, not hidden. |
| P1–P4 | Reference images show a peninsula (06), a tall unit to the ceiling and end-wall wall cupboards (02), a black range and a grey glossy floor (05) | Not copied. |

## 6. Questions for the owner (not blocking; listed in the final report)

1. Measure the gas point and the duct-hole centre from the hall-side wall face (A1), and the duct diameter (A2).
2. The fridge models (brand, size, colour, hinge side).
3. Tile 1's real size and whether it has book-match (A/B) faces.
4. Door leaves for doors 4 and H (A4).
5. Confirm Taupe and Cream on site with physical samples under the north light.
