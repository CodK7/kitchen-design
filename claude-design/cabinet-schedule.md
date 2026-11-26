# Cabinet schedule

Generated from `tools/_build/design.json` by `tools/write_docs.py`, the same data that builds `kitchen-design.glb`. Sizes in mm: width × height × depth (depth includes the front). Position: start-end along the wall, in metres (window wall and wall cupboards: d from the hall-side wall; hall and end walls: w from the window wall).

**Hinge side** is given as seen standing in front of the unit, facing it. Every opening front was swept in `check_rules.py`: 51 PASS · 0 FAIL · 6 NOTE; no front hits a fixed object, and no appliance or tall-unit door hits another front when both are open.

Finishes: **Taupe** `#8A715C` super-matt (bases, tall units, fridge-housing panels, island, bench); **Cream** `#E6D7C1` high gloss (the wall cupboards on all three walls). Pulls: slim brushed-bronze `#9C7A4F` bars (13 mm), long on drawers, vertical on tall doors. Plinth 150 high, set back 60, with the toe-kick light line. Carcasses 18 mm, backs 8 mm in a groove, soft-close hinges and runners throughout.

## Window wall (base run, worktop 0.91)

| Ref | Unit | W × H × D | Position | Front | Opening / hinge side | Contents |
|---|---|---|---|---|---|---|
| W01 | blind | 600 × 870 × 600 | 0.000-0.600 | none | none (blind corner, reached from W02) | blind corner (closed) |
| W02 | lemans | 450 × 870 × 600 | 0.600-1.050 | taupe_matt | door hinged right (d 1.05); LeMans shelves swing out | LeMans corner pull-out |
| W03 | door | 300 × 870 × 600 | 1.050-1.350 | taupe_matt | door hinged right (d 1.35) | shelves |
| W04 | oven | 900 × 870 × 600 | 1.350-2.250 | taupe_matt | oven drop-down door + bottom drawer | built-under oven 60 (A1-keyed) + bottom drawer |
| W05 | drawers3 | 450 × 870 × 600 | 2.250-2.700 | taupe_matt | 3 drawers, full extension, soft close | cutlery / utensils, pans, lids |
| W06 | drawers2 | 500 × 870 × 600 | 2.710-3.210 | taupe_matt | 2 deep drawers | deep drawers: plates, bowls |
| W07 | drawers2 | 500 × 870 × 600 | 3.210-3.710 | taupe_matt | 2 deep drawers | deep drawers: plates, bowls |
| W08 | drawers2 | 500 × 870 × 600 | 3.710-4.210 | taupe_matt | 2 deep drawers | deep drawers: plates, bowls |
| W09 | drawers3 | 900 × 870 × 600 | 4.210-5.110 | taupe_matt | 3 drawers | cutlery / utensils, pans, lids |
| W10 | drawers3 | 600 × 870 × 600 | 5.125-5.725 | taupe_matt | 3 drawers | cutlery / utensils, pans, lids |
| W11 | door | 600 × 870 × 600 | 5.725-6.325 | taupe_matt | door hinged left (d 5.725) | shelves |
| W12 | door | 300 × 870 × 600 | 6.325-6.625 | taupe_matt | door hinged left (d 6.325); open, it stops short of the end counter's drawers | shelves |
| W13 | open | 300 × 870 × 600 | 6.625-6.925 | none | open niche, no front: keeps the floor clear for the corner unit's door | open niche: cookbooks, baskets |

## Hall wall

| Ref | Unit | W × H × D | Position | Front | Opening / hinge side | Contents |
|---|---|---|---|---|---|---|
| H01 | open | 450 × 870 × 600 | 0.650-1.100 | none | open | open niche: cookbooks, baskets |
| H02 | dw | 600 × 870 × 600 | 1.100-1.700 | taupe_matt | integrated drop-down door | integrated dishwasher 60 |
| H03 | sink | 900 × 870 × 600 | 1.700-2.600 | taupe_matt | pair of doors: left leaf hinged left (w 2.60), right leaf hinged right (w 1.70) | sink base: 2 doors, waste-free plumbing |
| H04 | bin | 400 × 870 × 600 | 2.600-3.000 | taupe_matt | pull-out (full extension) | pull-out bins: 3 sorting bins |
| H05 | tall (water heater) | 600 × 2350 × 600 | 3.000-3.600 | taupe_matt, 2 doors | two doors, both hinged left (w 3.60, the door-H side), 110° hinges | lower door 0.15-1.51: brooms, mop, ironing board, cleaning; upper door 1.51-2.35: the water heater (electric, ASSUMED ≤ 60 L, Ø ≤ 0.50 x ≤ 0.78 h), ventilated top slot; the wall's pipe chase runs in a 50 mm service void behind the back panel |

## End wall

| Ref | Unit | W × H × D | Position | Front | Opening / hinge side | Contents |
|---|---|---|---|---|---|---|
| E01 | mwdrawer | 600 × 870 × 600 | 1.250-1.850 | taupe_matt | microwave drawer (top) + pan drawer | microwave drawer 60 (top, 0.47-0.87) + pan drawer |
| E02 | drawers3 | 450 × 870 × 600 | 1.850-2.300 | taupe_matt | pull-out | cutlery / utensils, pans, lids |
| TU | tall (corner, triangular) | 453 × 2350 × 990 | 0.000-0.990 | taupe_matt, one diagonal door in 2 leaves (453 wide) | one diagonal door in two leaves (0.15-1.51 and 1.51-2.35), 453 wide, hinged on the window-wall side (d 6.94, w 0.67, 50 mm proud of the worktop) on wide-angle 45° corner hinges, folds back 125° into the room | plan: window-wall side 320, end-wall side 990, diagonal front 453; lower leaf 0.15-1.51: brooms or tall bottles, 2 shelves; upper leaf 1.51-2.35: rarely used items; triangular shelves |
| FH | fridge housing | 1650 × 1950 × 700 | 2.370-4.020 | 3 taupe side panels to 1.95, open above | F1 and F2 doors hinged right (lobby side); open above, no cupboard (owner) | F1 + F2 free-standing; no cupboard over the fridges (owner): open to the ceiling for air |

## Wall cupboards (1.51-2.35): window wall, over the sink run, over the end counter (owner, 2026-11-20)

| Ref | Unit | W × H × D | Position | Front | Opening / hinge side | Contents |
|---|---|---|---|---|---|---|
| U01 | wall solid | 900 × 840 × 350 | 0.350-1.250 | cream_gloss | lift-up front (Blum Aventos HF or equal) | spices, oils, baking (beside the hob) (Blum Aventos lift-up) |
| U02 | wall solid | 900 × 840 × 350 | 4.225-5.125 | cream_gloss | lift-up front (Blum Aventos HF or equal) | glasses, cups (Blum Aventos lift-up) |
| U03 | wall glass | 600 × 840 × 350 | 5.125-5.725 | cream_gloss + glass | glass door hinged left (d 5.125) | lit display: glasses, ceramics |
| U04 | wall solid | 600 × 840 × 350 | 5.725-6.325 | cream_gloss | lift-up front (Blum Aventos HF or equal) | plates, bowls (Blum Aventos lift-up) |
| U05 | wall solid | 600 × 840 × 350 | 6.325-6.925 | cream_gloss | lift-up front (Blum Aventos HF or equal) | plates, mugs (Blum Aventos lift-up) |
| UH01 | wall blind corner | 800 × 840 × 350 | 0.000-0.800 | cream_gloss | lift-up front 450 (w 0.35-0.80); blind corner behind | corner: rarely used (front 450 at w 0.35-0.80) (Blum Aventos lift-up) |
| UH02 | wall solid | 900 × 840 × 350 | 0.800-1.700 | cream_gloss | lift-up front (Blum Aventos HF or equal) | glasses, mugs (Blum Aventos lift-up) |
| UH03 | wall solid | 900 × 840 × 350 | 1.700-2.600 | cream_gloss | lift-up front (Blum Aventos HF or equal) | plates, bowls: over the sink, drip rack inside (Blum Aventos lift-up) |
| UH04 | wall solid | 400 × 840 × 350 | 2.600-3.000 | cream_gloss | lift-up front (Blum Aventos HF or equal) | cleaning, tea towels (Blum Aventos lift-up) |
| UE01 | wall solid | 800 × 840 × 350 | 1.570-2.370 | cream_gloss | lift-up front (Blum Aventos HF or equal) | coffee, tea, cups (Blum Aventos lift-up) |

## Island

| Ref | Unit | W × H × D | Position | Front | Opening / hinge side | Contents |
|---|---|---|---|---|---|---|
| I01 | fridge_drawers | 600 × 670 × 580 | 1.960-2.560 | taupe_matt | 2 fridge drawers | 2 integrated fridge drawers (triangle) |
| I02 | drawers3 | 900 × 670 × 580 | 2.560-3.460 | taupe_matt | 3 drawers | cutlery / utensils, pans, lids |
| I03 | drawers3 | 900 × 670 × 580 | 3.460-4.360 | taupe_matt | 3 drawers | cutlery / utensils, pans, lids |
| I04 | drawers3 | 600 × 670 × 580 | 4.360-4.960 | taupe_matt | 3 drawers | cutlery / utensils, pans, lids |
| IS | fluted panel | 3060 × 670 × 32 | 1.930-4.990 | taupe_matt fluted 32 mm pitch, 7 mm deep | fixed | (closed: knee space under the 0.35 overhang) |

## The 1W bench

| Ref | Unit | W × H × D | Position | Front | Opening / hinge side | Contents |
|---|---|---|---|---|---|---|
| BN | built-in bench sofa | 1600 × 470 × 550 | 1.900-3.500 | taupe_matt: pair of 250 doors, 2 drawers 600, pair of 250 doors; walnut top 30 mm | two pairs of 250 doors opening from the middle (outer leaves hinged at d 1.90 / 3.50, inner at d 2.40 / 3.00); 2 drawers 600 | seat 0.47 (cushion 80 mm on the walnut board at 0.39); storage: table linen, trays, kids' things; 4 loose cushions 360-400 |

## Fillers, panels and worktops

| Item | Size / position | Note |
|---|---|---|
| Window-wall fillers | 10 mm at d 2.70-2.71; 15 mm at d 5.11-5.125 | scribed to the infill wall and the B4 line |
| Hall-wall filler | 30 mm at w 0.62-0.65 | at the corner, behind the window-wall run |
| Window-wall end filler | 15 mm at d 6.925-6.94 | between W13 and the corner unit |
| Wall-cupboard filler | 20 mm at d 1.25-1.27 | then 30 mm air to the hood plaster at d 1.30 |
| End-wall gap | 260 mm at w 0.99-1.25, plinth only | kept clear: the corner unit's door swings to w 1.123 |
| End-run filler | 70 mm at w 2.30-2.37 | against the fridge-housing panel |
| Island end fillers | 30 mm at d 1.93-1.96 and 4.96-4.99 | inside the fluted body |
| Worktops | 20 mm warm Calacatta-look stone `#EAE2D5`, top at 0.91, 600-640 deep, 20 mm upstand to 0.99 | runs round the slot window under its sill |
| Island slab | 60 mm honed stone, d 1.84-5.08 × w 1.82-3.02 (3.24 × 1.20), R200 corners, top 0.91 | knee overhang 0.35 on the stool side |
| Open shelves | 3 stone shelves (worktop stone), 240 deep × 30, at 1.64 / 1.95 / 2.26, d 2.33-2.68 (right of the hood) | lit underneath (L10), decor kept under 2.35 |
| Bench top | 30 mm oiled walnut, d 1.89-3.51 × w 4.98-5.55, at 0.39 | 80 mm velvet seat cushion on it (seat 0.47) |

## Counts

- Carcasses (bases, wall cupboards, heater unit): 30, widths in mm: 300 × 3, 400 × 2, 450 × 4, 500 × 3, 600 × 9, 800 × 2, 900 × 7.
- Corner unit (special, made to measure): window-wall side 320, end-wall side 990, diagonal door 453 in two leaves, to 2.35, opening 125° on wide-angle corner hinges.
- Island: 4 modules (600, 900, 900, 600) on the cooking side; a fluted taupe panel on the stool side.
- Appliances: 75 cm gas hob, built-under 60 oven, integrated 60 dishwasher, 60 microwave drawer, 2 integrated fridge drawers, F1 and F2 free-standing fridges, 1.00 m canopy hood inside the plaster mantel, coffee machine on the end worktop.
- Every width is from the standard set (300 / 400 / 450 / 500 / 600 / 800 / 900); bases 600 deep incl. front, wall cupboards 350.
