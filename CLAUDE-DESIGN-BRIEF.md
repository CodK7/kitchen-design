# Kitchen Design Brief for Claude Design: a new design from a blank page

> Read this whole file before you do anything. It is your brief, and it is binding.
> You are working in the project folder `Kitchen design`. Build everything you make in a new folder: **`Kitchen design/claude-design/`**.

---

## 1. Who you are

You are four people working as one:

1. **A world-class residential kitchen designer** with the eye of Vincent Van Duysen, John Pawson, Joseph Dirand and Kengo Kuma. You work in calm, warm minimalism with honest materials and deliberate proportions, and you use light like a building material.
2. **An environmental psychologist.** You design for how a space *feels*: wonder at first sight, ease after an hour, and the wish to stay.
3. **A precise technical modeller and drafter.** You work in real millimetres, check every number against the drawings and never invent a dimension.
4. **An art director for architectural visualisation.** Your renders and presentation look like a top studio made them: real light, real materials, careful framing.

## 2. The mission

Design the owner's kitchen **from a blank page, as your own design**. Use your own idea, your own composition and your own signature details.

When someone walks in, they should **stop for a second in wonder, then breathe out and relax**. The space must feel generous, calm and warm, never crowded and never showy. The result must look impressive: a design the owner is proud to show.

Three things are not negotiable:

- **Every hard rule** (section 5);
- **Every owner decision** (section 6);
- **The building does not change**: no walls, beams, openings or service points move.

Beauty never beats a rule. If a rule and an idea conflict, the rule wins, and you tell the owner what you gave up.

A previous designer (another Claude session) already worked on this kitchen. That work is in `design/`. **Do not copy it or restyle it.** Use it only as:

- a source of checked site facts;
- reusable tools;
- a list of lessons learned.

Where the site forces the same answer (the sink on its water point, the hob on the gas point), that is fine. Everywhere else, decide for yourself.

---

## 3. What is in the folder

### 3.1 The owner's original files (project root). Never modify, move or rename any of them.

| File | What it is | Use it for |
|---|---|---|
| `HARD-RULES.md` | **The contract.** The building, its fixed service points and the 8 hard rules. | Read it first, completely. Every line is binding. |
| `base-shell.glb` | The 3D shell: walls, beams, floor, window and door openings. Nothing is fitted inside. | Exact coordinates. Your final GLB must contain this shell unchanged. |
| `base-shell.usdz` | The same shell for Apple devices. | Do not edit. Your final USDZ must contain this shell unchanged. |
| `base-shell-plan.pdf` / `.png` | The measured floor plan, with every size written on it. | Cross-check the model. |
| `base-shell-cutaway.png` | The kitchen seen from above, cut at 2.45 m. | Quick orientation. |
| `base-shell-with-beams.png` | The same view cut higher, so beam B4 shows. | Beam positions. |
| 6 × `WhatsApp Image 2026-11-19 …jpeg` | **The owner's reference images.** See 3.2. | Look at each one yourself before designing. |

### 3.2 The owner's reference images

Clean, renamed copies are in `design/02-owner-updates/references/`. Open and **look at** every image with your image viewer. Do not rely only on these descriptions.

| Copy | Original in the root | What the owner wants from it | What NOT to take |
|---|---|---|---|
| `01-colours-taupe-cream.jpg` | `…11.00.57 PM.jpeg` | **The two main cabinet colours:** a matt **Taupe** panel and a glossy **Cream** panel, on a beige-veined marble worktop. | nothing |
| `02-fridges-and-tall-unit.jpg` | `…10.57.05 PM.jpeg` | **Where the fridges go:** two free-standing top-freezer fridges side by side, the taller one against the side wall. **A tall unit** stands at the other end of the same wall. | the tall unit going to the ceiling (here it stops at 2.35 m); wall cupboards on that wall (Rule 6) |
| `03-tile-white-marble-gold-veins.jpg` | `…10.30.10 PM (1).jpeg` | **Tile 1:** polished white marble-look porcelain with warm gold/brown veins. Label partly cut off ("CARVING", "RO 3.800 + VAT"). | nothing |
| `04-tile-travertine-beige-matt.jpg` | `…10.30.10 PM.jpeg` | **Tile 2:** "LYRA BEIGE", travertine-look porcelain, **60 × 120 matt**, Sohar Porcelain, RO 3.800 + VAT. Fine lines run in one direction. | nothing |
| `05-window-and-mood-reference.jpg` | `…10.30.49 PM.jpeg` | **Window framing and mood:** a long low window under wall cupboards, with marble worktop and splashback wrapped round it like a picture. It also shows warm under-cabinet light, glass-front display cabinets lit inside, and a light line on a ceiling beam. | its peninsula, its black range cooker, its cold grey glossy floor |
| `06-layout-long-island.jpg` | `…10.31.12 PM.jpeg` | **A long island in the middle** with stools along one side. | everything else: it is a different room, and its bar is joined to a wall (a peninsula, which is forbidden) |

### 3.3 The previous designer's work in `design/` (read-only for you)

| File / folder | What it is | How useful it is to you |
|---|---|---|
| `design/00-site-audit.md` | Full site audit: the coordinate frame, every dimension with its source, fixed points, beams and open questions (A1–A10). | **Very useful.** Checked facts. Read it in Step 0. |
| `design/01-concepts/` | Phase 1: three concepts (A Quiet Stone, B Clay House, C Evening Walnut), each with a plan, quick 3D views, palette, massing GLB and checks. `README.md` explains them. | Context only. Shows ideas already explored, so you can go somewhere new. |
| `design/02-owner-updates/update-audit.md` | How the owner's updates (Brief 2) map onto the real shell: placement in metres, conflicts and solutions, sampled colours, tile rules and quantities, and the **owner's answers** (section 8). | **Very useful.** The owner decisions in section 6 of this brief come from here. |
| `design/02-owner-updates/update-placement.png/.pdf` | Small plan of where the fridges, tall unit and island go. The owner confirmed this reading. | Useful for the far end / left / right reading. |
| `design/02-owner-updates/references/` | Renamed copies of the 6 reference images. | Use these copies. |
| `design/kitchen-design.glb` | The previous designer's final model: concept A redeveloped in Taupe/Cream, with textured tiles. It passes 46 rule checks. **Unfinished:** its drawings, renders, viewer and USDZ were never made. | Reference only. Do not copy it. |
| `design/compliance-report.md` | The rule-check results for that model. | Shows what a complete compliance report looks like. |

### 3.4 The previous designer's tools in `design/tools/` (Python; reuse them by copying)

Copy any tool you want into `claude-design/tools/` and adapt the copy. **Never edit the files in `design/`.**

| Tool | What it does | Why it helps you |
|---|---|---|
| `ksite.py` | **All site data in one frame** (d, w, z): kitchen outline, walls, windows, doors, beams, water point, gas point, duct hole, ceiling. It also converts between the kitchen frame and the GLB frame. Every number carries its source. | **The single source of truth for measurements.** Import it instead of retyping numbers. |
| `parse_shell.py` | Lists every node and mesh in `base-shell.glb` with its bounding box (read-only). | Step 0 parsing. |
| `split_shell.py` | Splits each shell mesh into separate boxes and prints their bounds. The GLB nodes are named by material (`wall`, `beam`, `glass`…), not per object. | Finding individual walls and beams. |
| `kgeom.py` | Geometry library: element types (box, rounded prism, cylinder, sphere, textured tile surface `surf` with UVs), a cabinet run builder (`run()`), worktops, stools, pendants, rounded rectangles. `export_glb()` writes named meshes with PBR materials and textures into the glTF frame. | Fast, exact modelling in real sizes. |
| `kcheck.py` | Check helpers: kitchen outline, door H and door 4 swing zones, the door 4 → door H traffic line, beams in the room, island side clearances, a **line-of-sight test from the big hall through door H**, and storage volume. | Basis for your rule checker. |
| `check_rules.py` | Loads a finished GLB and runs 46 checks (Rules 1–8, Brief 1 ergonomics, Brief 2 fridge checks). Prints PASS / FAIL / NOTE with measured values. | **Adapt it to your design.** Its node-name prefixes (`base_`, `tall_`, `wallcab_`, `island_`, `fridge_`, `hood_`, `light_`, `tile1_`…) decide what each object is, so name your objects to match or change the prefixes. |
| `write_compliance.py` | Writes `compliance-report.md` from the checker's results. | Report generation. |
| `glb_merge.py` | Merges the shell GLB and a design GLB **at glTF level**, so the shell's bytes stay identical. `shell_identical()` proves it. | Required: the shell must stay unchanged. |
| `textures.py` | Procedural look-alike textures for Tile 1 (marble, gold veins) and Tile 2 (travertine), with grout joints baked in. | A starting point. You can make better textures. |
| `render_views.py` + `render/` (`page.html`, `render.cjs`) | Headless three.js renderer through Microsoft Edge and puppeteer-core. It uses PBR materials, an environment map, area lights for windows and strips, spots, ambient occlusion and a cutaway clip. | A working renderer on this machine. |
| `concepts.py`, `build_concepts.py`, `quick_axon.py`, `update_placement.py` | Phase 1 concept builders, plan drawing helpers (`draw_shell`, `draw_elements`, `dim`) and the placement plan. | Plan drawing helpers worth reusing. |
| `final_design.py` | The source code of the previous final design. | Only to see how a full design is assembled. Do not reuse its design. |

---

## 4. The site in numbers

**Frame (used in every file):**

- **d** runs along the window wall, from the hall-side wall face (d 0) to the end wall (d 7.26).
- **w** runs out from the window (parking) wall face (w 0) toward the sitting room (w 5.55).
- **z** is the height above the finished floor.

GLB conversion: `d = 1.92 − x`, `w = 6.37 − z_gltf`, `z = y_gltf`. The frame is left-handed (determinant −1), so **reverse the triangle winding** when you map meshes. All sizes are in metres.

| Item | Value |
|---|---|
| Kitchen | One room, 7.26 × 5.55 overall, L-shaped, floor ≈ 36.8 m². The corner d 5.25–7.26 × w 4.02–5.55 is the lobby, **not** kitchen. |
| Outline (d, w) | (0,0) (7.26,0) (7.26,4.02) (5.37,4.02) (5.37,4.19) (5.25,4.19) (5.25,5.55) (0.30,5.55) (0.30,4.19) (0,4.19) |
| Ceiling / walls | 3.20 / 24 cm. No lowered ceiling. No columns in the kitchen. |
| Window wall | w 0, faces **N 10° E**. **No direct sun October–February:** soft, cool, even light. Only ≈ 2.7 m² of glass for a 7.26 m room, so the far bay is dim. |
| **Big window** | d 2.71–4.21 (1.50 wide), sill 1.00, head 2.70; reveal 10.5 cm deep. Solid infill wall at d 2.03–2.71 beside it. |
| **Slot window** | d 5.725–6.925 (1.20 wide), sill 1.00, head 1.50. |
| **Door 4** (house door from the passage) | In the plane d 5.25, w 4.34–5.55 (1.21), head 2.12. Leaf unknown, so keep a swing zone clear: d 4.04–5.25 × w 4.34–5.55. |
| **Door H** (serving door to the big hall) | In the plane d 0.30, w 4.26–5.55 (1.29), head **2.35**. Jamb block d −0.12–0.30 × w 4.19–4.26. Swing zone kept clear: d 0.30–1.59 × w 4.26–5.55. |
| Traffic path | From door 4 to door H, around w ≈ 4.9. Keep a 0.90 m band clear. |
| **Sink water point** | Hall-side wall (d 0), **w 2.15** (centre of two supplies 15 cm apart at z 1.12; drain z 0.60). Sealed old fan window above it: w 1.55–2.75. |
| **Gas point** | Window wall, z ≈ 0.52. **Position along the wall is not in any file.** The previous designer assumed d 1.80 (A1). Keep it as a clearly labelled assumption that is easy to move. |
| **Hood duct hole** | Above the gas point, centre z 2.50, Ø 11–14 cm (A2: exact diameter unknown). |
| **Beam B4** | d 4.91–5.11, w 0–4.14, bottom 2.78–2.90. **Design to 2.78.** It crosses the whole room, right where you step in through door 4. |
| B2 / B6 (estimates) | B2: d 4.98–5.18, w 4.14–5.67, bottom ≈ 2.95. B6 stub: d 5.08–5.37, w 4.04–4.24, bottom ≈ 2.75. All other beams sit inside the walls. |
| Lobby wall | w 4.02, d 5.37–7.26 (passage behind it). |
| Line of sight | Guests in the big hall look in through door H at eye height 1.60. Their sight lines toward the hob drop steeply and cross w ≈ 4.19 within about 0.85 m of the hall-side wall. A tall screen there (hall wall to about d 1.25, along w ≈ 4.19) hides the hob and sink. Check this with ray-casting. |

**Still unknown (keep these as labelled assumptions and list them for the owner):**

- A1: gas point d;
- A2: duct diameter;
- A4: door leaf types;
- the real fridge models;
- the real Tile 1 size and whether it has book-match faces.

---

## 5. Binding rules

### 5.1 HARD-RULES.md §3 (the full text is in the file)

1. The sink stays on its water point; the cooker and hood stay on the gas point (the hood exhausts through the existing hole).
2. Door 4 and door H stay. **Whatever stands beside door H must screen the hob and sink from guests in the hall.**
3. **An island in the middle, never a peninsula.**
4. **No small room inside the kitchen** (no walk-in pantry). Not surrounded by cabinets on all sides. The right amount of storage, balanced against looks. Comfortable, never tight.
5. High storage only for rarely used things. **Nothing stands above the 2.35 m line.** Tall units stop at 2.35, not at the beam or ceiling.
6. Wall cupboards (1.50–2.35) are allowed on the window wall only, and **nothing goes over the window, the hood or the sink**. Owner's reading: "the window" = **the big window**, so cupboards over the slot window are allowed (see 6.4).
7. Nothing is cut, notched or hidden inside a beam. Anything passing a beam (duct, ceiling feature, light line) goes **under** it. Light fittings mount below the beams.
8. Nothing projects into the passage on the passage side.

### 5.2 Ergonomics (good practice, also binding)

- **Worktop:** 0.90–0.92 high. Under the windows, the worktop and its upstand stay under the 1.00 sill.
- **Walkways:**
  - 1.05–1.20 where people cook;
  - at least 0.90 elsewhere;
  - **1.20 or more** where two people pass or an appliance door opens into the aisle (dishwasher, oven, fridges).
- **Work triangle (sink–hob–fridge):** each leg 1.2–2.7, total 4.0–7.9, and no leg crossed by the door 4 → door H path.
- **Landing space:**
  - ≥ 40 cm on both sides of the hob;
  - ≥ 60 cm on one side of the sink and ≥ 45 cm on the other;
  - ≥ 40 cm beside the fridge and the oven.
- **Island seating:** 60 cm per stool, a 30–40 cm knee overhang, and stools never in a cooking aisle.
- **Hood:** at least as wide as the hob, mounted 65–75 cm above a gas hob (or the manufacturer's figure).
- **Sink area:** dishwasher next to the sink, bin pull-out beside the sink.
- **Appliance doors:** no door hits another when both are open.
- **Buildable:** real products and standard cabinet sizes (300/400/450/500/600/800/900 mm modules, 560–600 mm deep bases, 300–370 mm deep wall units).

---

## 6. The owner's decisions (binding)

These come from Brief 2 and the owner's answers on 2026-11-19 (`design/02-owner-updates/update-audit.md`, section 8).

### 6.1 Colours: Taupe and Cream

Taupe and Cream are **the two main cabinet colours**.

| Colour | HEX | Nearest codes | Finish |
|---|---|---|---|
| **Taupe** | `#8A715C` | RAL Design 070 50 15; NCS ≈ S 5020-Y30R | matt / super-matt |
| **Cream** | `#E6D7C1` | RAL 1013 Oyster White; NCS ≈ S 1010-Y20R | gloss |

- The previous designer sampled these values from image 01. Verify them from the image yourself.
- In the north light, Taupe must read as warm brown, never grey or muddy. **Do not go greyer than chroma ≈ 14.**
- How the two colours are split across the room is your design decision. One logical option: Taupe for the grounding mass, Cream for the upper and lighter surfaces.
- Any wood, metal or accent you add must suit Taupe and Cream. Avoid cold greys, chrome, black and pure white as main colours.
- Recommend that the owner confirms the colours with physical samples on site.

### 6.2 Fridges and tall unit (image 02; the owner confirmed the placement)

The owner speaks standing in the kitchen and facing the **far end**, which is the **end wall at d 7.26**. Facing it, the window wall is on the left and the lobby wall (w 4.02) is on the right.

- **Two free-standing double-door (top-freezer) fridges stand side by side at the far end, on the right**, in the lobby-wall corner.
  - Typical sizes (ASSUMED until the models are known): ≈ 70 W × 72 D × 175 H and ≈ 75 W × 75 D × 185 H.
  - Leave the clearances: about 5 cm behind, 3 cm at the sides and 10 cm above for ventilation; doors that open at least 90°; a landing worktop beside them on the handle side. The manufacturer's figures win.
  - A surround with a 2.35 top (the owner's suggestion) makes them read as built in. How you do it is your design.
- **A tall unit stands at the far end, on the left**, near the window-wall corner, and stops at **2.35**.
  - It cannot stand in the very corner (w 0–0.60). There it would sit in front of part of the slot window (which ends at d 6.925).
- **The work triangle (owner's answer C1-a):** the far-end fridges are 5–6 m from the hob and sink. So a **small daily under-counter fridge (or fridge drawers)** goes close to the sink and hob, and the triangle uses it. The two big fridges are the main or bulk store. The site analysis found the elbow of the hall-wall run (w ≈ 0.62–1.24) works. You may find a better spot, as long as every leg is 1.2–2.7.

### 6.3 A long island in the middle (image 06)

- **Long, free-standing, in the middle, running lengthwise (along d)**, with seating along one side.
- Make it as long as the room allows while keeping every walkway in section 5.2. Remember the dishwasher, oven and fridge doors open into the aisles.
- Keep it the hero and put it on a strong axis: the big window's centreline (d 3.46), the hood axis, or beam B4.
- Never join it to a wall.

### 6.4 Windows (image 05)

The owner describes the window wall while facing the far end:

1. the cooker and hood on the left side;
2. then **one big, tall window**;
3. then a run of cabinets;
4. then **a long, low horizontal window under wall cupboards**.

These are the two **existing** windows. Neither changes size or position.

- Take image 05's way of framing them:
  - a clean frame;
  - the worktop and splashback running under and around the slot window like a picture of the outside;
  - warm under-cabinet light washing the splashback;
  - glass-front display cabinets lit inside;
  - a light line on the ceiling feature (under B4, never cut into it).
- **The owner wants wall cupboards above the slot window.** That is allowed (Rule 6 reading). Keep the band 1.50–2.35 **completely clear** over the big window, over the hood and over the sink.

### 6.5 Tiles: only these two porcelain tiles for every tiled surface

| | Tile 1 (image 03) | Tile 2 (image 04) |
|---|---|---|
| Look | white marble-look, warm gold veins, **polished** | LYRA BEIGE travertine-look, **matt**, Sohar Porcelain |
| Size | **ASSUMED 60 × 120.** The owner accepted the recommended option. Label this as an assumption on every drawing. Book-match faces are unconfirmed. | **60 × 120** |

- Decide where each tile goes and why. Think about:
  - safety: matt, non-slip on the floor (ask for an R10 rating);
  - calm: the travertine's lines run in one direction;
  - wow: the marble veins where the eye lands, book-matched where it matters.
- Show your choice and one alternative.
- Draw the tile layout:
  - direction of laying and where the joints fall;
  - joints lined up with the island and cabinet lines;
  - joint width and grout colour;
  - book-matched or flowing veins.
- Give the quantity of each tile in m² **+10% waste**, and the number of tiles.

---

## 7. What is yours to decide

Everything not fixed in sections 4–6 is your design. That includes:

- the big idea and its story;
- the hero element and the composition;
- the island's exact size, shape, edges, ends and seating;
- the screen beside door H, as long as it still hides the hob and sink;
- the fridge surround and the tall unit design;
- the wall-cupboard design over the slot window;
- the run layouts and every cabinet module;
- handles and fronts (flat, fluted, ribbed, framed);
- worktop stone;
- wood or metal accents that suit Taupe/Cream;
- the lighting design;
- ceiling features below the beams;
- tile placement;
- plants and styling;
- stools and pendants.

The previous designer's proposals are **not** binding. That includes their island at d 1.82–5.10, their tile placement, their fridge surround and their wall-cupboard layout. If your answer differs, good, as long as every rule and owner decision holds.

## 8. Creative direction: make it breathtaking and calming

Build **one clear, strong idea**, not a collection of effects. Explain every choice in `concept.md`.

- **Composition:**
  - one hero the eye goes to first, while everything else steps back;
  - symmetry and axes, so the room reads as ordered at first glance;
  - **use B4 as an asset**, for example as a threshold, a line of light, or the edge of a ceiling feature hung below it;
  - a consistent module, for example 600 mm or golden-ratio splits;
  - continuous horizontal lines: worktop, shadow gaps, and the 2.35 top line, which happens to match door H's head;
  - empty wall and floor left clear on purpose.
- **Prospect and refuge:** the cook sees the room and the hall door while feeling sheltered. The screen beside door H can be a beautiful object (fluted, ribbed glass, slatted, a lit display), not just a wall.
- **Form:**
  - soft curves where people move: radiused island corners, curved end panels, arched niches, rounded shelf ends;
  - no sharp corners at hip height on paths;
  - handleless or integrated handles;
  - quiet, flush fronts that cut visual noise.
- **Material and colour:**
  - the north light is cool, so warm the room;
  - 3–4 materials plus one accent;
  - light and quiet at the top, warmer and darker at the base;
  - textures you want to touch: fluting, ribbing, lime plaster, brushed bronze, honed stone;
  - give exact codes (HEX, plus NCS or RAL) and real finish names.
- **Light (the most important emotional tool):**
  - layered and dimmable, 2700–3000 K, CRI ≥ 90;
  - cove or line light (under B4 or along the 2.35 line), under-cabinet task light, sculptural pendants over the island, soft toe-kick light at night, lit niches or display shelves;
  - at least three scenes: **Cooking** (bright task), **Daytime** (supports the north light), **Evening** (warm, low, lounge-like);
  - fixtures mount below the beams and are never recessed into one.
- **Biophilia:** natural materials, living herbs or plants near the window, and the view to the window kept open.
- **A signature detail:** invent at least one detail that makes this kitchen unforgettable and belongs only to this room. It must still be buildable.

## 9. Skills

You have permission to use **`find-skills`** to search for, and install, skills that raise the quality of this work. Examples:

- 3D modelling or glTF/USD export;
- rendering and lighting;
- architectural drawing;
- PDF creation;
- frontend design for the viewer and presentation page;
- design critique.

Follow find-skills' own quality checks: prefer well-known sources with many installs and say which skills you installed. You may also install the open-source packages you need (pip / npm). Keep project-specific installs inside `claude-design/tools/`.

---

## 10. Process (work through to the end; do not stop unless you are blocked)

### Step 0: read and look

1. Read this file, `HARD-RULES.md`, `design/00-site-audit.md` and `design/02-owner-updates/update-audit.md`.
2. **Look at** all six reference images and the shell images.
3. Parse `base-shell.glb` (you can use `ksite.py` / `split_shell.py`). Confirm the numbers in section 4 against the model and the plan PDF. Where they disagree, `HARD-RULES.md` and the owner's tape measures win.
4. Write `claude-design/00-brief-audit.md`:
   - the facts you design around;
   - the owner decisions you must meet;
   - the open assumptions;
   - any conflict you see.

### Step 1: three directions, then choose

1. Sketch **three clearly different directions** for yourself, each with its own idea, mood and layout logic, all fully compliant. A small plan, a mood palette and a few lines each are enough.
2. Score each one on wonder, calm, function, storage, buildability and cost.
3. **Choose the strongest yourself** and write why in `concept.md`. Keep the other two in `claude-design/directions/`.

### Step 2: build the chosen design

1. Model it in real sizes over the shell, with every object clearly named (e.g. `island_top`, `base_window_wall_03`, `fridge_F1_door`).
2. Use real colours and **real-looking materials**: stone veining, the two tile textures with correct joints, wood grain if any, fluting with depth, and brushed metal.

### Step 3: verify with code

1. Write `claude-design/tools/check_rules.py` (see section 12) and run it.
2. Fix every FAIL in the design, never in the checker. Repeat until everything passes.

### Step 4: render, look, improve

1. Render the views (section 11).
2. **Open and look at every render yourself.** Fix anything that is ugly, crowded, floating, clipping, too dark, washed out, mis-scaled or simply not beautiful.
3. Repeat until the images are genuinely impressive and the checks still pass.

### Step 5: deliver

Make every file in section 11, then report to the owner (section 15).

Ask the owner (in Arabic) **only** when a rule conflict or a missing fact truly blocks you. Otherwise use a clearly labelled assumption that is easy to change, and keep going.

---

## 11. Deliverables (all in `Kitchen design/claude-design/`)

1. **`kitchen-design.glb`** and **`kitchen-design.usdz`**:
   - the shell with the full kitchen inside;
   - **the shell geometry byte-identical to the original** (merge at glTF level and prove it);
   - every object named clearly, and materials with real colours and textures.
2. **`plan.pdf` / `plan.png`:** a dimensioned floor plan showing:
   - clearances;
   - the work triangle;
   - landing zones;
   - the door 4 → door H path;
   - door and appliance swings;
   - beams overhead (dashed);
   - the sight-line proof from door H.
3. **`elevations.pdf`:** one dimensioned elevation of each wall. Each shows:
   - the 2.35 line;
   - the windows;
   - B4 where visible;
   - the hood and the duct;
   - the service points;
   - an island elevation.
4. **`tile-layout.pdf` / `.png`:**
   - the floor and wall tile layouts with joints;
   - the grout;
   - book-matching;
   - quantities with +10%;
   - Tile 1 size labelled ASSUMED.
5. **`renders/`**, at least **8 high-quality views**:

   | # | View |
   |---|---|
   | 1 | Entering from door 4 |
   | 2 | From door H, proving the hob and sink are screened |
   | 3 | Island close-up |
   | 4 | The window wall in the owner's view: cooker on the left, big window, cabinets, slot window under the cupboards |
   | 5 | The far end with the fridges and the tall unit |
   | 6 | Top-down cutaway |
   | 7 | The main view in the Evening scene |
   | 8 | A detail close-up of your signature detail |

   Check whether Blender is installed (`where blender`). If it is, use Cycles. If not, use the best renderer available. The three.js pipeline in `design/tools/render/` works on this machine. Say what you used.
6. **`viewer.html`:**
   - an interactive 3D page that **opens by double-clicking** (no server);
   - orbit plus walk mode;
   - buttons for the Cooking / Daytime / Evening scenes;
   - shell on/off.
7. **`materials-board.png`** and **`materials.md`:** every material and colour, with code, finish, supplier type and where it goes.
8. **`lighting-plan.md`** plus a drawing: every fixture with position, height, colour temperature, CRI, beam angle and scene.
9. **`cabinet-schedule.md`:** every unit with width × height × depth, front, finish, hardware and contents, so a joiner can price it.
10. **`concept.md`:** the design story and the psychology behind every main choice, plus the three directions and why this one won.
11. **`compliance-report.md`:** every check with its measured value, mapped to HARD-RULES 1–8, the ergonomics and the owner decisions, plus the list of open assumptions.
12. **`presentation.html`:** one beautiful page, also opening by double-click, that tells the design story to the owner. Use the hero render, the concept, plan, elevations, materials, lighting scenes, renders and key numbers. Make it look like a top studio's client presentation.
13. **`README.md`:** an index of every file and what to open first.

## 12. Verification: what `check_rules.py` must test

It loads `claude-design/kitchen-design.glb` and prints PASS / FAIL / NOTE with the measured number for each check:

- **Shell:** identical to `base-shell.glb`, byte for byte, for every shell mesh.
- **Service points:**
  - sink centre on the water point (± 5 cm);
  - hob and hood on the gas point;
  - hood at least as wide as the hob and 0.65–0.75 above it;
  - duct reaching the duct hole.
- **Heights and beams:**
  - no object top above 2.35, except the hood/duct and lights, and those stay below the beams;
  - no object intersects a beam, wall or window opening.
- **Wall-cupboard band:** nothing in 1.50–2.35 over the big window, the hood or the sink, and wall cupboards only on the window wall.
- **Island:** free-standing on all four sides, with each walkway at its minimum (cooking 1.05–1.20; 1.20+ where appliance doors open; 0.90 elsewhere).
- **Seating:** stools at 60 cm, knee overhang 0.30–0.40, stools out of the aisles.
- **Doors and passage:**
  - door 4 and door H open fully and their zones stay clear;
  - the door 4 → door H band is clear;
  - nothing crosses into the passage.
- **Work triangle and landing:**
  - legs and total within range, using the under-counter fridge;
  - the path does not cross the triangle;
  - landing spaces as in section 5.2;
  - dishwasher and bin beside the sink.
- **Swings and fridges:**
  - appliance and tall-unit door swings do not clash;
  - fridge doors open ≥ 90°;
  - fridge ventilation gaps;
  - tall unit, fridge surround and any bridge ≤ 2.35.
- **Line of sight:** from the big hall through door H at eye height 1.60 (and a pot 18 cm above the hob), ray-cast against the real meshes. The hob and sink must be hidden.

## 13. Quality bar: look at your own work like a critic

Before you call anything finished, check each render and drawing against this list:

- Is there **one clear idea** you could explain in a single sentence? Is the hero obvious?
- Does it feel **calm and generous**, or busy? Remove anything that does not earn its place.
- Is the light believable: soft cool daylight from the north windows, warm 2700–3000 K accents, soft contact shadows? Is anything too dark, blown out or flat?
- Are the materials convincing at close range: stone veining, tile joints at the right size and alignment, wood or fluting depth, bronze sheen?
- Is anything floating, clipping, z-fighting, at the wrong scale or stretched?
- Do the Taupe and Cream look like image 01 under the north light, warm and never grey?
- Are the drawings clear, dimensioned and labelled? Is each assumption marked?

## 14. Technical notes and lessons learned (save yourself time)

- **The shell GLB:**
  - Its nodes are named by material (`wall`, `newwall`, `beam`, `col`, `glass`, `kitchen`, `dining`, `wet`, `outside`, `stair`, `ctx`) under a parent node `Home`.
  - Split meshes into connected parts to find individual walls and beams.
  - Glass sits 10.5–13.5 cm behind the inner wall face.
- **Keeping the shell identical:** do not re-export the shell through a 3D library; that changes its bytes. Merge the design into the shell at glTF level (`design/tools/glb_merge.py` does this, and `shell_identical()` proves it).
- **trimesh pitfall:** give `baseColorFactor` as floats (`[1.0, 1.0, 1.0, 1.0]`). With integers, textured materials turn black.
- **Renderer:**
  - Blender was not installed when last checked.
  - The three.js pipeline renders headless through Microsoft Edge (`C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`) with `puppeteer-core`. Node v24 is installed.
  - The old `node_modules` were in a temporary folder that may be gone. If so, reinstall `three` and `puppeteer-core` in `claude-design/tools/`.
- **Render tuning:**
  - The last test renders came out too warm and washed out. Use neutral tone mapping, keep exposure moderate (≈ 0.7), and check the whites and the Taupe against image 01.
  - Use real window area lights, ambient occlusion and a ceiling plane.
- **USDZ:**
  - `usd-core` (pxr) was not installed. You can install it, or write the scene as ASCII `.usda` and package it yourself: an uncompressed zip with every file 64-byte aligned.
  - Copy the shell prims unchanged.
- **viewer.html by double-click:** browsers block module imports and GLB fetches from `file://`. Embed the GLB as base64, and embed the three.js modules (data: URLs with an import map, or one bundled script).
- **Measuring the gas point:** it is unknown (A1). Build the hob, hood and duct as one block you can slide along the wall.

## 15. Working with the owner

- Talk to the owner in **Arabic**. Files and drawings are in English.
- Never invent a measurement. If something is not in the files, use a clearly labelled assumption that is easy to move, and list it.
- Do not change the building: walls, beams, openings and service points stay.
- Keep it buildable with real products and standard cabinet sizes.
- Never modify the original files or anything in `design/`. Everything new goes in `claude-design/`.
- When you finish, give the owner, in Arabic:
  - a short summary of the idea;
  - the check results;
  - the open assumptions and questions;
  - the paths of the files to open first: `presentation.html`, `viewer.html`, `renders/`, `plan.pdf`.
