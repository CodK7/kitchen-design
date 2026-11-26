# Owner updates (Brief 2): Step 0 audit

Status: **read and placed on paper only, nothing built yet.** One conflict (C1) and a few unknowns need the owner's answer first. See the end of this file.

What I read and looked at first:

- `HARD-RULES.md` again.
- `../00-site-audit.md`, my own file.
- All six reference images, opened and looked at one by one. Copies are in `references/`; the originals in the project root were not touched.

The placement plan is `update-placement.png` / `.pdf`. It uses the same frame as the Phase 1 plans:

- **d** = distance from the hall-side wall face toward the end wall;
- **w** = distance out from the window wall;
- **z** = height above the finished floor.

The window wall is at the bottom of the plan and the far end is on the left.

---

## 0. The six reference images (what is actually in them)

| Copy in `references/` | Original file (project root) | What I see |
|---|---|---|
| `01-colours-taupe-cream.jpg` | `WhatsApp … 11.00.57 PM.jpeg` | An Instagram post: a matt **Taupe** panel and a glossy **Cream** panel side by side on a beige-veined marble worktop, with two round swatches labelled Taupe and Cream. |
| `02-fridges-and-tall-unit.jpg` | `WhatsApp … 10.57.05 PM.jpeg` | 3D views of one end wall. From left to right: a full-height tall unit, a base counter with wall cupboards over it, then **two free-standing top-freezer fridges** (Toshiba-type), the taller one at the right against the side wall. The same room has a round-ended breakfast bar. |
| `03-tile-white-marble-gold-veins.jpg` | `WhatsApp … 10.30.10 PM (1).jpeg` | A polished white marble-look tile with warm gold/brown veins, roughly 2:1 landscape. The label is cut off. I can read "687", "…20", "CARVING", "…DIA" and "3.800 + VAT", but **not the size**. |
| `04-tile-travertine-beige-matt.jpg` | `WhatsApp … 10.30.10 PM.jpeg` | A beige travertine-look tile with fine vertical lines. The label reads "FARB – LYRA BEIGE / **60×120 MATT** / SOHAR PORCLN / RO 3.800 + VAT". |
| `05-window-and-mood-reference.jpg` | `WhatsApp … 10.30.49 PM.jpeg` | A long low window under wall cupboards, with marble worktop and splashback wrapped around it, warm under-cabinet light, glass-front display cabinets lit inside, and a timber ceiling beam with a light line. It also shows a peninsula, a black range cooker and a cold grey glossy floor; these three are **not** taken. |
| `06-layout-long-island.jpg` | `WhatsApp … 10.31.12 PM.jpeg` | A plan of a different room: a long island (about 60 + 80 + 50 cm segments) with 3 stools, cabinets along the walls, and a bar joined to a wall (a peninsula). |

---

## 1. Colours: Taupe and Cream

**In my words:** Taupe and Cream become the two cabinet colours of the whole kitchen. I take the real values from photo 01 instead of the starting swatches. Each surface gets the finish that suits it, the palette is checked again for north light, and every accent that fights these two colours goes.

### Sampled from image 01

Median of clean patches, avoiding highlights:

| Patch | HEX |
|---|---|
| Taupe round swatch | #886E57 |
| Taupe matt panel, upper / middle | #92765F / #8C715A |
| Cream round swatch | #E1D1B8 |
| Cream gloss panel, shade / lit | #E1CFB8 / #E7D5C0 |
| Wall behind (for reference) | #E4D8CD |
| Marble worktop (for reference) | #DDCBB8 |

### Working colours and nearest codes

| | HEX | CIELab (D65) | Nearest codes | Compared with the brief's start point |
|---|---|---|---|---|
| **Taupe** | **#8A715C** | L 49.5 · C 16.7 · h 67° | **RAL Design 070 50 15**; NCS ≈ **S 5020-Y30R**. No RAL Classic is close: 1019, 8025 and 7006 are all ΔE ≈ 9–10, so do not use them. | #8B7866 is greyer (C 13.3). The photo is warmer and a little deeper. |
| **Cream** | **#E6D7C1** | L 86.6 · C 12.8 · h 83° | **RAL 1013 Oyster White** (ΔE ≈ 2.5); RAL Design 080 85 15; NCS ≈ **S 1010-Y20R** | #EDE3CF is lighter. The photo's Cream is a touch deeper and warmer. |

The photo is a phone picture of a post, so white balance can drift. These codes are the nearest matches; **confirm them with physical A4/A3 samples looked at on site in the kitchen's own north light** before ordering.

### Finish per surface

| Surface | Colour | Finish | Why |
|---|---|---|---|
| Island body (the hero) | Taupe | super-matt, anti-fingerprint (≤ 10 GU) | It is the grounding mass. Matt keeps Taupe warm; gloss would mirror the cool north sky and read greyer. It also hides hand marks at hand height. |
| Base units (window run, hall run, end-wall counter) | Taupe | super-matt | One calm, dark band at the bottom of the room. |
| Tall unit (far end, left) | Taupe | super-matt | Belongs to the floor-standing mass. |
| Fridge surround: side panels | Taupe | super-matt | Makes the two free-standing fridges read as built in. |
| Fridge surround: top bridge (1.95–2.35) | Cream | gloss | Keeps the top of the room light. |
| Wall cupboards over the slot window | Cream | gloss (≈ 70–80 GU) or semi-gloss | Upper, light surfaces that bounce the weak north light back into the room, as the Cream panel does in the reference. |
| Glass display ends of those cupboards | clear or light-bronze glass, Cream inside | LED inside | Reference 05. |
| Hood canopy | Cream | satin | Light and soft beside the big window. Satin is easier to wipe than matt near grease. |
| Screen fin beside door H | Taupe | matt, fluted | It must still screen the hob and sink from the hall (Rule 2). It is now Taupe instead of oak. |
| Worktops | warm white with soft beige veins (like the worktop in photo 01), honed | | Final stone to be matched to Tile 1. |
| Walls and ceiling | warm white, a step lighter and less coloured than Cream | matt | The Cream cabinets must still read against the wall. |
| Metal accent | champagne / brushed bronze (tap, hood band, glass-door frames) | | Warm, and sits between Taupe and Cream. |

### North-light check

No direct sun reaches the kitchen. The north sky light is cool and diffuse, roughly 6500–7500 K.

- Taupe colours with chroma below about 14 turn grey and muddy in this light. At C 16.7 and hue 67°, the Taupe stays warm brown. **Rule for any substitute: do not go greyer than C ≈ 14.**
- Cream at C 12.8 stays creamy without going yellow.
- Artificial light: 2700 K (accent) to 3000 K (tasks), CRI ≥ 90. Then both colours look the same at night as on the sample board.

### Dropped, because they fight Taupe and Cream

- rift oak (concept A);
- walnut and Emperador Dark (C);
- sage-olive, terracotta and unlacquered brass (B);
- black and cool greys, chrome;
- the black range cooker and the grey glossy floor from reference 05.

The stools change to a deeper Taupe leather or a Cream bouclé.

---

## 2. Fridges and the tall unit

**In my words:** Two free-standing double-door (top-freezer) fridges stand side by side at the far end, on the right. A tall cupboard stands at the far end, on the left, and stops at 2.35 m. Both fridges need ventilation, doors that open past 90°, and a landing worktop beside them. A Taupe/Cream surround with a 2.35 m top makes them look built in.

### How I read "far end", "left" and "right"

The owner speaks while standing in the kitchen and facing the far end. In this shell, the long axis of the kitchen runs from the hall side (d 0) to the **end wall at d 7.26**. Facing it:

- the **window wall is on the left**: hood, then big window, then cabinets, then slot window, exactly as the owner describes the window wall in update 4;
- the **lobby wall (w 4.02) is on the right**.

So:

- **far end** = the end wall;
- **left** = its corner with the window wall;
- **right** = its corner with the lobby wall.

This also matches reference 02 (tall unit left, counter in the middle, fridges right). **The owner must confirm this reading on `update-placement.png` before I build it.**

### Placement on the end wall (w measured from the window wall; ASSUMED fridge sizes)

| w | Item | Notes |
|---|---|---|
| 0.00–0.62 | Corner of the window run | The worktop turns the corner. The tall unit cannot stand in this corner: it would sit in front of the slot window (which ends at d 6.925). |
| 0.62–1.22 | **Tall unit** 60 W × 60 D, plinth 0.10, **top 2.35** | Taupe. Its door swings into the open floor at d 6.06–6.66. |
| 1.22–2.37 | **Landing worktop** 1.15 m, top 0.91 | On the handle side of the fridges (≥ 0.40 needed). No wall cupboards above it: Rule 6 allows them only on the window wall, so the reference's end-wall cupboards are not copied. |
| 2.37–2.39 | Surround side panel | Taupe. |
| 2.42–3.12 | **F1** ≈ 70 W × 72 D × 175 H | ASSUMED. Back at d 7.21 (5 cm rear vent), front at d 6.49. 3 cm gaps at both sides. |
| 3.15–3.17 | Middle surround panel | Taupe. |
| 3.20–3.95 | **F2** ≈ 75 W × 75 D × 185 H | ASSUMED. Front at d 6.46. 5 cm hinge-side gap. |
| 4.00–4.02 | Surround side panel at the lobby wall | Taupe. |

Above the fridges:

- a top bridge at **1.95–2.35** across the whole fridge bay (Cream gloss);
- at least 10 cm of air over F2, with an open back or vented slot so warm air can leave;
- nothing above 2.35, so Rule 5 is met.

### Clearances

- **Doors:** both fridges are hinged on the right (lobby side), with handles toward the landing worktop.
  - At 90°, F1's door stands along w 3.12 and F2's door along w 3.95 (reaching d 5.71). The two doors never clash and both stay inside the kitchen.
  - Many fridges need about 135° to pull out the crisper drawers. That may need 10 cm (not 5 cm) on F2's hinge side, so **check the real model's manual**.
- **Ventilation:** 5 cm at the back, 3 cm at the sides and 10 cm above as a working allowance. The manufacturer's figures win.
- **Aisle:**
  - island end (d 5.10) to the F1 front (d 6.49): **1.39 m** (≥ 1.20 is needed where appliance doors open);
  - with F1's door fully open, 0.69 m still passes;
  - F2 does not face the island.
- **Landing:** 1.15 m worktop beside F1, on the handle side.

### Conflicts and solutions

| # | Rule | Conflict | Solution |
|---|---|---|---|
| **C1** | Brief 1 work triangle: each leg 1.2–2.7 m, total 4.0–7.9 m | With the fridges at the far end, hob → fridge = **5.17 m** and fridge → sink = **5.92 m** (total ≈ 13.0 m). The sink and hob cannot move: they sit on the water and gas points. | **(a) Recommended:** add a 60 cm under-counter fridge (or two fridge drawers) at the hall-run elbow (w 0.64–1.24, where the Phase 1 tall fridge was). The legs go back to 1.21 and 1.25 (total 4.42), and the two big fridges become the main or bulk store. **(b)** The owner accepts the long legs as a deliberate choice; I record it as an accepted deviation and the checker reports it as "owner-accepted". **Needs the owner's choice.** |
| C2 | Brief 1: "full-height flush panels that hide the fridge" | The owner now wants free-standing fridges with their own visible fronts. | The Taupe surround with its Cream 2.35 top bridge frames them so they read as built in. The owner's explicit wish wins over the general style line. The fridge colour (inox / beige glass / champagne) should suit Taupe; ask with the models. |
| C3 | Rule 6 (wall cupboards only on the window wall) and Rule 5 (2.35 top) | Is the bridge over the fridges a "wall cupboard on the end wall"? | **My reading:** no. It is the top of a **floor-standing tall housing**: its side panels stand on the floor and it stops at 2.35, like every tall unit. Brief 2 itself suggests this surround. Recorded here; the checker will test it as a tall unit (top ≤ 2.35). |
| — | Rule 8 (nothing into the passage), door-4 zone | none | All fridge and tall-unit doors swing inside the kitchen. The lobby wall at w 4.02 is solid. The door-4 zone (d 4.04–5.25, w 4.34–5.55) is untouched. |
| — | Rule 7 (beams) | none | The end-wall beam is inside the wall at 2.85. Everything stops at 2.35. |

---

## 3. Long island in the middle

**In my words:** One long island stands free in the middle and runs along the length of the kitchen, with stools along one side, like the plan in image 06. I take only the idea: that plan's bar is joined to a wall, which is a peninsula and is forbidden. The island is made as long as this room allows while every walkway stays at 1.05–1.20 m (1.20 where appliance doors open). It sits on a strong axis.

### Sizing

- **Hall-side end:** the hall-run fronts are at d 0.62 and the dishwasher opens there, so the end is at d ≥ 0.62 + 1.20 = **1.82**.
- **Far end:** the fridge fronts are at d 6.46–6.49 and their doors open toward the island, so the end is at d ≤ 6.46 − 1.20 = **5.26**.
- **Recommended: d 1.82–5.10 (3.28 m long) × w 1.77–2.87 (1.10 m deep).**
  - Its centre is d 3.46, which is **exactly the axis of the big window**, so the island sits on the window's centreline.
  - Its far end lines up with the far face of **beam B4** (d 4.91–5.11), so two strong lines agree.
  - Alternative: the maximum 3.44 m (d 1.82–5.26). It gains 16 cm, but its centre moves 8 cm off the window axis. I recommend the axis.
- **Body and seats:**
  - Body w 1.77–2.52, Taupe. Worktop overhang 0.35 on the south side for knees.
  - **5 stools at 0.60** on the south side (seat centres d 2.26 / 2.86 / 3.46 / 4.06 / 4.66), facing the window and the cooking.

### Walkways

| Between | Width |
|---|---|
| Hob run (window side) and island | **1.15** (cooking aisle, 1.05–1.20). No oven under the hob; the oven stays in a tall column on the hall run as in Phase 1. If the owner wants an oven under the hob, the island moves 5 cm to w 1.82 and this aisle becomes 1.20. |
| Hall run (dishwasher) and island | **1.20** |
| Island and fridges | **1.39** |

On the south side, the stools take up to about w 3.45. From there to the door 4 ↔ door H traffic band (w ≈ 4.45–5.35) there is more than 1.0 m.

### Conflicts

None. The island is free on all four sides (Rule 3), sits inside the kitchen and keeps the door zones clear (Rule 8). It is a low element, so Rule 2's screen still hides the hob and sink from the hall.

---

## 4. Windows

**In my words:** The owner describes the window wall like this: cooker and hood first, then one big tall window, then a run of cabinets, then a long low window under wall cupboards. These are the two windows that already exist, and neither changes:

- big window: 1.50 × 1.70, d 2.71–4.21, sill 1.00, head 2.70;
- slot window: 1.20 × 0.50, d 5.725–6.925, sill 1.00, head 1.50.

The design must make the wall look like that description and like reference 05.

### Check against the shell

Seen from inside, facing the window wall, the order from left to right is:

1. hob and hood on the gas point (d 1.80);
2. the big window;
3. cabinets;
4. the slot window near the far end.

That is the owner's sequence. The brief's words "near the left end of the wall" for the slot window do not fit this view: seen this way, the slot window is at the right-hand (far) end. Since neither window moves, this does not change what is built; I only note it.

### What I take from reference 05

- **A clean frame:**
  - Slot window: reveals and head wrapped in Tile 1, with a slim champagne-bronze edge trim, so it reads like a picture.
  - Big window: plain plaster reveals, and a stone or Tile 1 sill in line with the 9 cm upstand.
- **Worktop and splashback running under and around the slot window:** the worktop at 0.91, a 9 cm upstand to the 1.00 sill, and Tile 1 continuing round the reveals.
- **Warm under-cabinet light** (2700 K) washing that splashback, under the new wall cupboards.
- **Glass-front display cabinets with inner light:** the two end doors of the new wall-cupboard run.
- **A light line on the ceiling feature:** the B4 light line from Phase 1, a surface profile under the beam soffit, never cut into the beam (Rule 7).

**Not taken:** the peninsula, the black range cooker, the cold grey glossy floor.

### Wall cupboards over the slot window (owner's new wish), and how I read Rule 6

- **Rule 6 text:** "nothing over the window, the hood or the sink".
- **Reading, as Brief 2 asks:** "the window" means **the big window**.
  - Space that stays **completely clear**: over the big window (d 2.71–4.21), over the hood (d 1.27–2.33, including its canopy) and over the sink (hall wall, w 1.77–2.53).
  - Wall cupboards **are allowed over the slot window**. This agrees with the plan note "slot 1.20 × 0.50 … in the end bay under its cupboards (N-53)".
  - This reading replaces the stricter reading I took in `00-site-audit.md` (A5).
- **Proposal:**
  - Wall cupboards at **d 5.39–7.26** (1.87 m), **centred on the slot window** (centre d 6.325).
  - Depth 0.35, bottom 1.55 (5 cm above the window head for the frame), top **2.35**.
  - Cream gloss, with glass-front display doors at both ends lit inside and LED under the run.
  - Between the big window and this run, 1.18 m of plain wall stays open, under beam B4 and its light line.
  - Alternative: start the run at d 5.16 to line up with B4. This adds storage but loses the symmetry around the slot window.
- **Conflicts:**
  - Rule 6: solved by the reading above.
  - Rule 5: the top is 2.35.
  - Rule 7: B4's bottom is 2.78 or more, so the 2.35 top stays clear of it.
  - The final bottom height follows the Tile 1 module (see 5), somewhere between 1.51 and 1.55.

---

## 5. Tiles

**In my words:** Use only the two porcelain tiles for every tiled surface. Put each where it works best (floor, splashback, island ends, hood wall), thinking of safety, calm and the "wow". Show my choice and one alternative, draw how they are laid, and give the quantities with 10% waste.

### The two tiles

| | Tile 1: white marble-look, gold veins, **polished** | Tile 2: LYRA BEIGE travertine-look, **matt**, Sohar Porcelain |
|---|---|---|
| Size | **Unknown.** The label is cut off. **Ask the owner.** | **60 × 120 cm** (label) |
| Price on the label | RO 3.800 + VAT | RO 3.800 + VAT |
| Character | Bright and lively; veins are the "wow" | Calm, one direction of fine lines |

### My choice

| Where | Tile | Why |
|---|---|---|
| **Floor** (whole kitchen) | **Tile 2**, matt | Matt is much less slippery than polished; ask Sohar for an **R10 / wet-pendulum** rating. Its one-direction lines run along the island and calm the room. Its beige ties Taupe and Cream together. |
| **Hood wall** (feature panel) | **Tile 1**, book-matched | d 0.89–2.71 × z 0.91–2.70, symmetric on the hob axis d 1.80. It ends exactly at the big window's reveal and at the window-head line (2.70). The veins mirror on the axis. This is where the eye lands from door H's side of the room. |
| **Splashback band** round the window wall, slot-window surround, end-wall counter, hall-run splash | **Tile 1** | One bright band at worktop level. Veins flow continuously round the slot window like a picture frame (reference 05). |

### Alternative

| Where | Tile |
|---|---|
| Floor | Tile 2 (same) |
| **Island waterfall ends** (2 × 1.10 × 0.91) and the hood wall | **Tile 1**, book-matched. The island ends become the wow. This works best if Tile 1 is a large slab such as 120 × 240, so each end is one piece. |
| Splashback band | **Tile 2** on the walls: one calm material all round, with the marble kept for the two focal points. |

### Layout rules (drawn in full later in `tile-layout.pdf/png`)

**Floor, Tile 2:**

- Long side along **d**, parallel to the island and the long axis of the room. **Stack bond** (no offset), so long joints run straight along the island.
- **Setting out:** one tile is centred on the window/island axis (d 3.46), so the island sits symmetric on the pattern.
  - Cross-joints then fall at d 0.46, 1.66, 2.86, 4.06, 5.26 and **6.46, which is the fridge front line**.
  - A long joint runs on the **island centreline (w 2.32)**, so the long joints at w 1.72 and 2.92 sit 5 cm outside each island edge, symmetric.
  - The cut strips end under the window run and hall run (d 0–0.46, w 0–0.52), where nobody sees them.
- **Joints:** 2 mm, rectified edges, levelling clips.
- **Grout:** warm beige matched to the tile, for example Mapei Ultracolor Plus 132 "Beige 2000" or equal. Choose it on a sample board.
- Lay the floor under the cabinets too. The free-standing fridges need it, and future changes stay easy.

**Walls, Tile 1:**

- Book-matched on the hood axis d 1.80. Veins flowing and continuous round the slot-window reveals.
- **Joints:** 1.5–2 mm, grout white with a slight warm tint.
- The splash band height is set to the Tile 1 module once its size is known, so there is no thin strip. For example, a 60 cm band from a 60 × 120 tile laid horizontally puts the wall-cupboard bottom at 1.51.
- **Ask whether this Tile 1 series comes with book-match faces (A/B).** Without them, the mirror effect is not possible.

### Quantities (preliminary: the final figures come with the tile layout)

**Tile 2, floor:**

- Whole kitchen floor 36.83 m² + 10% = **40.5 m²**, which is about **57 tiles** of 0.72 m² (about 41 m²).
- If the floor under the cabinets is left out (but kept under the fridges): about 29.3 m² + 10% = **32.3 m²**.
- Large-format tiles with many cuts often need 12–15% waste. 10% follows the brief; ask the shop about box size and returns.

**Tile 1, my choice:**

| Surface | m² |
|---|---|
| Hood wall panel (d 0.89–2.71 × 0.91–2.70) | 3.26 |
| Window-wall band (d 0–0.89) | 0.57 |
| Upstand + sill at the big window | 0.44 |
| Band between the big window and the wall cupboards (d 4.21–5.39) | 0.76 |
| Slot-window zone (band less opening, plus reveals, head and sill) | 1.28 |
| End wall (corner + landing counter) | 1.14 |
| Hall-run splash (w 0.64–3.20, if option (a)) | 1.64 |
| **Total** | **9.1 m² + 10% = 10.0 m²**, plus about one extra box for choosing book-matched pairs |

**Alternative:**

| Tile | Surfaces | m² |
|---|---|---|
| Tile 1 | hood wall + island ends (3.26 + 2.00) | 5.3 m² + 10% = **5.8 m²** |
| Tile 2 | floor as above, plus the splash band (5.8 m²) | 5.8 m² + 10% = **6.4 m²** extra |

---

## 6. Conflict register

| # | Update | Rule | Status |
|---|---|---|---|
| C1 | Fridges at the far end | Brief 1 work triangle (legs 5.17 / 5.92 m) | **Ask the owner:** (a) under-counter fridge at the hall elbow (recommended), or (b) accept |
| C2 | Free-standing fridges | Brief 1 "panels hide the fridge" | Solved: Taupe surround with a 2.35 Cream top bridge |
| C3 | Fridge surround top bridge | Rules 5 and 6 | Solved by reading: a floor-standing tall housing ≤ 2.35 (recorded) |
| R6 | Wall cupboards over the slot window | Rule 6 | Solved by reading: "the window" = the big window; big window, hood and sink stay clear (recorded; agrees with N-53; replaces site-audit A5) |
| P1 | Reference 06 peninsula | Rule 3 | Not copied; the island is free on all sides |
| P2 | Tall unit "to the ceiling" in reference 02 | Rule 5 | Stops at 2.35 |
| P3 | End-wall wall cupboards in reference 02 | Rule 6 | Not copied; landing worktop only |
| P4 | Black range, grey glossy floor (reference 05) | Brief 2 | Not taken |

## 7. Questions for the owner (asked in Arabic)

1. **C1:** add the small under-counter fridge at the hall elbow (recommended), or accept the long triangle?
2. Confirm the reading on `update-placement.png`: far end = end wall, tall unit on the left (window-wall corner), fridges on the right (lobby-wall corner).
3. Which Phase 1 concept is the base? I recommend **A · Quiet Stone**, recoloured Taupe/Cream. The updates replace its end wall and lengthen its island. B's nook and C's dining table no longer fit with the fridges at the far end.
4. **Size of Tile 1**, and whether it has book-match faces.
5. The **real fridge models** (brand / model, colour, hinge side).
6. Still open from Phase 1:
   - A1: gas point position along the window wall;
   - A2: duct hole diameter;
   - A4: door leaves for door 4 and door H.

## 8. Owner's answers (2026-11-19)

| Question | Answer | What it means for the build |
|---|---|---|
| C1, work triangle | **(a) Small under-counter fridge** | A 60 cm under-counter fridge (or fridge drawers) goes at the hall-run elbow (w 0.64–1.24). The triangle is back to 1.96 / 1.25 / 1.21 m. The two big fridges at the far end are the main store. |
| Far end / left / right | **Reading confirmed** | End wall: tall unit at w 0.62–1.22, landing worktop at 1.22–2.37, fridges at 2.37–4.02, as in `update-placement.png`. |
| Base concept | **A · Quiet Stone** | Recoloured Taupe/Cream. New end wall. Island lengthened to d 1.82–5.10. Oak dropped and the fin turns Taupe. Wall cupboards added over the slot window. |
| Tile 1 size | The owner chose "the recommended option" | **ASSUMED 60 × 120** (same size and same RO 3.800 price as LYRA BEIGE), labelled as an assumption on every drawing until the real size is known. |

Still open, so the build will use labelled assumptions:

- the fridge models (sizes 70×72×175 / 75×75×185 assumed);
- whether Tile 1 has book-match faces;
- A1 gas point, A2 duct diameter, A4 door leaves.
