# Phase 1: three concepts

All three keep the same fixed things:

- the sink sits on the water point on the hall-side wall (w 2.15);
- the hob and hood sit on the gas point on the window wall (d 1.80, still **assumed**, see A1 in `../00-site-audit.md`);
- doors 4 and H stay as they are;
- a screen beside door H hides the hob and the sink from the big hall;
- the island stands free in the middle;
- nothing goes above 2.35 m, and nothing is cut into a beam.

Each concept has its own folder:

| File | What it is |
|---|---|
| `plan.png` / `plan.svg` | Dimensioned plan (metres), legend, key numbers, quick-check result |
| `view-3d.png` | Quick 3D view: eye height, from the passage beside door H, looking toward the end wall and window wall |
| `view-cutaway.png` | Quick 3D view: cut-away from above, walls cut at 2.45 m |
| `palette.png` | Colour and material swatches with HEX and the nearest NCS / RAL |
| `<slug>.glb` | Massing model in the same coordinates as `base-shell.glb` (drop both into any glTF viewer) |
| `checks.json` | 29 quick rule checks, aisles, work triangle, landing space, storage, sight lines |

`concepts-overview.png` puts all three side by side.

The 3D views are quick massing views made with three.js, not final renders. Blender is not installed on this machine, so later renders will also use three.js.

---

## A · Quiet Stone (صمت الحجر)

**Story:** The kitchen is one calm block of stone in warm white light. The window wall has a single long run with no wall cupboards. Under the big window, a stone shelf holds herbs. The tall storage is grouped on the end wall around a lit arched niche, so the far wall looks like a piece of furniture. The island is a honed quartzite monolith with waterfall ends, lit by three alabaster globes. An oak fluted fin beside door H screens the cooking zone from the hall.

- Island: d 2.01–4.91 × w 1.77–2.87 (2.90 × 1.10), 4 stools on the south side.
- End wall: freezer column at w 1.22–1.82, arched niche at 1.82–2.82, larder at 2.82–3.42 (all topped at 2.35).
- Palette: bone matt fronts, rift oak, Taj Mahal quartzite, travertine floor, brushed bronze.

## B · Clay House (بيت الطين)

**Story:** A soft, handmade kitchen. Sage-olive fronts sit on a terracotta floor. The window run ends in a rounded open shelf, and a burnished tadelakt pier with a round end screens door H. The pill-shaped island is fluted oak. The end corner has a built-in banquette nook with a round table for slow breakfasts. A tall pantry stands on the lobby wall.

- Island: d 2.06–4.86 (pill shape), 3 stools; nook table at (6.10, 1.15) with 2 chairs.
- Corner wall cupboards at d 0–1.17 only (Rule 6).
- Palette: sage-olive matt, oak, limestone-look worktop, cotto floor, unlacquered brass, terracotta zellige.

## C · Evening Walnut (أمسية الجوز)

**Story:** A warm evening kitchen in dark walnut and cream. A 90 cm olive-green range is the focal point under a cream hood. Wall cupboards (cream, so the top of the room stays light) stand at d 0–1.17 and 4.26–5.66, away from the window, hood and sink. Open walnut shelves stand by door H. The island runs straight into a walnut dining table for four.

- Island: d 2.01–4.91 × w 1.82–2.92, plus a table at d 4.91–6.31 with 4 chairs and a linear pendant.
- Palette: oiled walnut, cream matt lacquer, Emperador Dark leathered, Moleanos limestone floor, dark bronze.

---

## Scores (1–5, 5 = best; cost: € cheap … €€€ dear)

| | Wonder | Calm | Function | Storage | Buildability | Cost |
|---|---|---|---|---|---|---|
| **A · Quiet Stone** | 5 | 5 | 4 | 3 (≈ 6.5 m³) | 4 | €€€ |
| **B · Clay House** | 4 | 4 | 4 | 4 (≈ 5.3 m³, plus the nook bench) | 3 | €€ |
| **C · Evening Walnut** | 4 | 3–4 | 5 | 4–5 (≈ 5.8 m³, plus wall cupboards) | 4 | €€€ |

Storage is the usable cabinet volume measured from the models (`checks.json → storage_m3`).

## Shared numbers (from `checks.json`)

| | A | B | C |
|---|---|---|---|
| Quick checks | 29 / 29 | 29 / 29 | 29 / 29 |
| Aisle, hob side / hall side | 1.15 / 1.39 | 1.15 / 1.44 | 1.20 (range) / 1.39 |
| Work triangle, sink–hob / hob–fridge / fridge–sink | 1.96 / 1.25 / 1.21 | same | same |
| Sight lines from the hall to the hob / sink (rays through door H) | 0 of 1927 / 0 of 1122 visible | same | 0 of 1931 / 0 of 1122 |

## Rules each concept comes close to

- **All:**
  - The fridge–sink leg is 1.21 m, just above the 1.20 m minimum.
  - The gas point position (d 1.80) is an assumption; if it is wrong, the hob, hood and the left end of the run move with it.
- **A:** The end wall is one tall composition (2.35 top, Rule 5). The arched niche must stay a niche, never a doorway or a walk-in larder (Rule 4).
- **B:**
  - The banquette nook must stay open on two sides, so it never becomes a small room (Rule 4).
  - The pier screen ends at d ≈ 1.25, just clear of the door-H swing zone.
- **C:**
  - The range side needs the full 1.20 m aisle, so that is exactly what it has.
  - Behind the seated table chairs there is only 0.95 m on the west side.
  - Its wall cupboard at d 4.26–5.66 sits just 5 cm from the big window reveal.
