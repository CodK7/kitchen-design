# North Lantern · new kitchen design

A north-facing kitchen made into a lantern: warm materials (taupe, cream, a warm stone, travertine, thin bronze lines), with light that seems to come out of the furniture itself. Cream gloss wall cupboards run over the sink, along the window wall either side of the big window, and over the end counter; a triangular tall unit fills the far corner. A floating stone island sits on the window's axis. The owner's small bench sofa stands at 1W.

**Checker:** 51 PASS · 0 FAIL · 6 NOTE, all measured on the model itself (`tools/check_rules.py`).

## Open these first

| File | What it is |
|---|---|
| [`presentation.html`](presentation.html) | The design story for the owner, as one page, in **English or Arabic** (the switch at the top; the choice is remembered, and `presentation.html?lang=ar` opens it in Arabic). Double-click to open; arrow keys move between slides. Every picture on the slides is the photo-real version, and slide 08 shows all fourteen views. |
| [`viewer.html`](viewer.html) | The kitchen in 3D. Double-click to open; it needs no internet. It has Orbit and Walk modes (W A S D, or the ▲▼ pad on a phone), the Cooking, Daytime and Evening scenes, the shell On / Cut / Off, and eleven saved views. The **Photos** button shows the fourteen photo-real views (it opens on the photo of the saved view chosen last). The **EN / عربي** switch in the title card changes the whole interface. |
| [`renders/`](renders/) | Fourteen Cycles renders, 1920 × 1200 (list below). |
| [`renders-photo/`](renders-photo/) | The same fourteen views as photo-real images, made by an AI image model from the renders and colour-matched back to them (see below). |
| [`plan.pdf`](plan.pdf) / [`plan.png`](plan.png) | The dimensioned plan at 1:25. It shows the walkways, the work triangle, the landing zones, every door and appliance swing, the path from door 4 to door H, the beams (dashed), the sight-line proof from door H and the checker results. |

## Every file

### Model
| File | Contents |
|---|---|
| `kitchen-design.glb` | The owner's shell plus the whole kitchen: 425 named elements under `KITCHEN_design`, with real colours and textures. The shell meshes are byte-identical to `base-shell.glb`; this is checked. |
| `kitchen-design.usdz` | For Apple devices (AR Quick Look). The root layer references the owner's `base-shell.usda` **unchanged**, copied out of `base-shell.usdz` with the same SHA-256, plus the kitchen layer. Pixar's validators report 0 errors. The proof is in `tools/_build/usdz_proof.json`. |

### Drawings
| File | Contents |
|---|---|
| `plan.pdf`, `plan.png` | Floor plan, 1:25 (see above). |
| `elevations.pdf` | One dimensioned elevation of each wall, plus the island. Each shows the 2.35 line, the windows, B4, the hood and duct, and the service points. The single sheets are in `drawings/elevation-1..4.png`. |
| `tile-layout.pdf`, `tile-layout.png` | Floor and wall tiles with every joint, the grout, the book-matching and the quantities (+10%). The Tile 1 size is marked ASSUMED. |
| `lighting-plan.pdf`, `drawings/lighting-plan.png` | Every fitting, coloured by circuit, with the schedule and the scenes. |
| `materials-board.png` | All 16 finishes, next to three views of the room (the photo-real versions). |

### Documents
| File | Contents |
|---|---|
| `concept.md` | The story and the psychology behind each main choice, the three directions and why this one won, and the owner's second round (the video and the 1W bench) and third round (the wall cupboards, the corner unit, the screen taken out). |
| `materials.md` | Every material and colour, with its code, finish, type of supplier, where it goes and its relative cost. |
| `lighting-plan.md` | Circuits L1 to L10 with position, height, colour temperature, CRI and beam angle; the three scenes; control and wiring. |
| `cabinet-schedule.md` | Every unit with width × height × depth, front, finish, hardware, hinge side and contents, plus the fillers, panels and worktops. There are 30 carcasses in standard widths, plus the made-to-measure triangular corner unit. |
| `compliance-report.md` | All 57 checks with measured values, mapped to HARD-RULES 1 to 8, the ergonomic rules and the owner's decisions; how the shell is proven unchanged; the open assumptions. |
| `00-brief-audit.md` | Step 0: what each source file says and where the sources disagree. |
| `directions/` | The three first directions (A, B, C), as images, with their README. |

### Renders (`renders/`, Blender Cycles)
| # | File | View |
|---|---|---|
| 1 | `01-door4.png` | Entering from door 4 |
| 2 | `02-door-h.png` | From door H: the water-heater unit hides the sink; the hob is open since the screen came out (owner) |
| 3 | `03-island.png` | The island close-up (also the hero image) |
| 4 | `04-window-wall.png` | The window wall as the owner sees it: wall cupboards to the hood, the hob, the big window, then cupboards and the lit glass cabinet to the corner unit |
| 5 | `05-far-end.png` | The far end: the corner unit, the coffee counter with its small cupboard, both fridges (open above) |
| 6 | `06-cutaway.png` | Top-down cutaway |
| 7 | `07-evening.png` | The main view in the Evening scene |
| 8 | `08-detail.png`, `08b-detail.png` | The signature details: the island slab floating over its line of light, and the lit glass display cabinet on the window wall |
| 9 | `09-cooking.png` | The hearth: hob, plaster hood, open stone shelves |
| 10 | `10-oblique.png` | Bird's-eye overview, with the shell cut |
| 11 | `11-bench.png` | The owner's bench sofa at 1W |
| 12 | `12-sink-wall.png` | The hall wall: wall cupboards over the sink run to the corner, then along the window wall to the hood |
| 13 | `13-corner.png` | The triangular corner unit, its diagonal door shown open 125° with the shelves inside |

### Photo-real versions (`renders-photo/`)

Each render was given to an AI image model (Google Gemini image generation; the first tests used FLUX.1 Kontext) with one instruction: turn it into a real photograph and keep the camera, the layout, every shape and every colour. The model keeps the layout well but lets the colours drift a little (the taupe turns greyer), so `tools/photo_finish.py` takes the low-frequency colour back from the render and keeps the photo's fine texture. The finished images are `renders-photo/<view>.jpg` (1306 × 816); the model's raw outputs are kept in `renders-photo/_raw/`. The renders, the drawings and the model stay the reference for sizes; a reflection or a small object in a photo may differ.

## How it was made

- **Renderer:** Blender 5.3 Cycles (the `bpy` module in `tools/.venv-blender`) on the CPU. Each render is 1920 × 1200, 256 adaptive samples, OpenImageDenoise, AgX. `viewer.html` uses three.js 0.170 with the same camera views and light levels as the renders.
- **Skills installed** (find-skills, from well-known sources with many installs): `threejs-loaders` (GLB embedding and loading for the viewer) and `blender-materials` (the PBR recipes for stone, metals, glass, velvet and walnut).
- **Packages** (all inside `tools/`): `bpy` and `usd-core` in `.venv-blender`; `three`, `esbuild`, `puppeteer-core` and the Arabic fonts `@fontsource/ibm-plex-sans-arabic` and `@fontsource/markazi-text` in `node_modules`; Python 3.14 with `trimesh`, `numpy`, `matplotlib` and `Pillow`.
- The originals and `design/` were never modified.

## How to rebuild everything

Run these from `claude-design/tools/`. Use `py -3.14` and set `PYTHONIOENCODING=utf-8`.

```bash
py -3.14 build_design.py                          # design.json -> kitchen-design.glb (shell merged at glTF level)
py -3.14 check_rules.py                           # 57 checks -> _build/checks.json
.venv-blender/Scripts/python export_usdz.py       # kitchen-design.usdz + proof (also re-run check_rules.py after it)
py -3.14 write_compliance.py                      # compliance-report.md
py -3.14 write_docs.py                            # cabinet-schedule.md, lighting-plan.md
py -3.14 drawings.py plan elev tiles light board  # plan, elevations, tiles, lighting drawing, materials board
.venv-blender/Scripts/python render_blender.py final 01-door4 02-door-h 03-island 04-window-wall 05-far-end 06-cutaway 07-evening 08-detail 08b-detail 09-cooking 10-oblique 11-bench 12-sink-wall 13-corner
py -3.14 photo_finish.py                          # renders-photo/*.jpg from the AI outputs in renders-photo/_raw/ (see above)
py -3.14 drawings.py board                        # again, so the board picks up the photo-real views
py -3.14 build_viewer.py                          # viewer.html (everything inlined)
py -3.14 build_presentation.py                    # presentation.html (everything inlined)
```

The design lives in one place, `tools/_build/design.json`, which `build_design.py` writes. The model, the checks, the drawings, the documents, the viewer and the presentation are all generated from it, so they always agree.

## Still to confirm on site

1. The gas point along the window wall. It is drawn at d 1.80; anywhere from 1.70 to 2.20 works, and the hob, hood and shelves move with it (the wall cupboard left of the hood is then made to fit).
2. The duct hole's diameter and position. It is drawn as Ø 125 at 2.50.
3. The water heater's model and size. It is drawn up to 60 L.
4. The pipe chase on the hall wall. It was read from the video at about w 3.3 to 3.5.
5. The two fridges' models. The housing allows about 70 × 72 × 175 and 75 × 75 × 185.
6. The size of Tile 1. It is assumed to be 60 × 120, and the supplier must also confirm the book-matching.
7. The bench's exact position at 1W, and the keypad positions.
