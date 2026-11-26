# Lighting plan

Drawing: `drawings/lighting-plan.png` (also `lighting-plan.pdf`). Generated from `tools/_build/design.json` by `tools/write_docs.py`; every fitting below exists in `kitchen-design.glb` under the node names given, and the Blender renders light the room with these same fittings at these same levels.

## Idea

The windows face north, so daylight is cool, soft and gone early. The lighting answers with warmth placed **inside the architecture**: a glow above every 2.35 top, strips under the wall cupboards on three walls, a line of light beside B4, a lit glass display cabinet, light under the island slab and the bench, a picture light on the painting. Ceiling cylinders do the general work only when cooking. Everything is 2400-3000 K and CRI 90 or better, so food, stone and taupe read true.

## Schedule

| ID | Fitting | Nodes in the GLB | Qty | Position | Mount height | K | CRI | Beam | Output | Scenes (dim %) |
|---|---|---|---|---|---|---|---|---|---|---|
| L1 | Ceiling cylinders | `light_down_01..11` | 11 | see plan | 3.06 bottom (surface) | 2700 K | 95 | 36° | 650 lm each | Cooking 100 · Daytime 0-30 · Evening 20 |
| L2 | Island pendants, ribbed amber glass | `light_pendant_1..3` | 3 | d [2.56, 3.46, 4.36], w 2.42 | 1.66 bottom (0.75 over the slab) | 2400 K | 95 | diffuse 360° | 400 lm each | Cooking 70 · Daytime 0 · Evening 40 |
| L3 | Light line along B4 | `light_line_B4` | 1 | d 5.12-5.17 (1 cm off B4's west face), w 0.30-3.95 | 2.71-2.75 on 3 rods from the ceiling slab; top below B4's worst 2.78, nothing fixed to the beam | 3000 K | 90 | 110° diffused | 800 lm/m | Cooking 60 · Daytime 30 · Evening 50 |
| L4 | Under-cabinet strips | `light_under_wallcab*` | 4 | window wall d 0.37-1.23 and 4.24-6.91, hall wall w 0.37-2.98, end wall w 1.59-2.35; 0.25 from the wall | 1.51 | 3000 K | 95 | 120° | 900 lm/m | Cooking 100 · Daytime 60 · Evening 30 |
| L5 | Hood task light | `light_hood_task` | 1 | d 1.42-2.18 | 1.61 | 3000 K | 95 | wide | 2 x 400 lm | Cooking 100 · Daytime 0 · Evening 0 |
| L6 | Uplight on the 2.35 tops | `light_up_*` | 5 | corner unit, heater unit, wall cupboards (window wall x 2, hall wall) | 2.35 (on top, facing up) | 2700 K | 90 | 120° | 500 lm/m | Cooking 30 · Daytime 0 · Evening 70 |
| L7 | Display cabinet inside | `light_wallcab_window_wall_03_inside` | 1 | d 5.14-5.71 | 2.32 | 2700 K | 95 | 120° | 300 lm/m | Cooking 30 · Daytime 30 · Evening 80 |
| L8 | Toe-kick and island glow | `light_toe_*, light_island_slab` | 6 | the three runs, the island plinth, the bench plinth + under the slab | 0.01 / 0.83 | 2700 K | 90 | 120° | 200 lm/m | Cooking 0 · Daytime 0 · Evening 60 (night path 10) |
| L9 | Picture light | `light_painting` | 1 | over the bench painting | 1.95 | 2700 K | 97 | wall-wash | 350 lm | Cooking 0 · Daytime 20 · Evening 60 |
| L10 | Hood shelves, under-shelf lines | `light_shelf_hood_right_*` | 3 | d 2.33-2.68, w 0.19 | 1.61 / 1.92 / 2.23 | 2700 K | 95 | 60° down | 250 lm/m | Cooking 40 · Daytime 0 · Evening 70 |

## Scenes

| Scene | What it is for | What carries it |
|---|---|---|
| **Cooking** | prep, cooking, washing up | L1 ceiling cylinders 100, L4 under-cabinet strips and L5 hood task 100, L2 pendants 70, L3 60; the rest low |
| **Daytime** | the north light does the work | L4 strips at 60, the L3 light line and the L7 display cabinet at 30, so the room never looks grey |
| **Evening** | guests | L6 glow over the 2.35 tops 70, L7 display cabinet 80, L10 shelves 70, L9 picture light 60, L8 toe and slab glow 60, L3 50, L2 40, L4 30; downlights 20 |

## Control and wiring

- Every circuit is dimmable (DALI-2 or phase-cut, chosen with the electrician). A scene keypad at door H and one at door 4; positions to confirm on site.
- Night path: L8 toe lights at 10 % on a motion sensor between 22:00 and 06:00.
- LED drivers sit in the voids above the 2.35 tops (reached through the top fronts) and in the bench plinth; nothing is buried in the ceiling over the hob.
- **Beam B4**: nothing is fixed to the beam. The L3 light line hangs on three rods from the ceiling slab, 31 mm clear of the beam's face, its top below the worst-case 2.78.
- Profiles: aluminium with opal diffusers, bronze anodised where seen (L3, L4, L10); recessed in the plinth and slab edge for L8.
- Wet zone: the hood task light (L5) and the under-cabinet strips (L4, the sink run included) are IP44 or better.

## Open points

- Keypad positions and the driver locations need the electrician's layout.
- L1 positions avoid beam B4 and the hood; if the ceiling has services above, shift a cylinder along its row, not across.
- Picture-light output (L9) depends on the final painting; 350 lm at 2700 K, CRI 97 is the starting point.
