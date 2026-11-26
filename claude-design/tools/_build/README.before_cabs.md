# North Lantern · new kitchen design

A north-facing kitchen made into a lantern: warm materials (taupe, cream, a warm stone, travertine, thin bronze lines), with light that seems to come out of the furniture itself. At door H, a reeded-glass screen, lit from inside, hides the hob and the sink from the big hall. A floating stone island sits on the window's axis. The owner's small bench sofa stands at 1W.

**Checker:** 52 PASS · 0 FAIL · 5 NOTE, all measured on the model itself (`tools/check_rules.py`).

## Open these first

| File | What it is |
|---|---|
| [`presentation.html`](presentation.html) | The design story for the owner, as one page, in **English or Arabic** (the switch at the top; the choice is remembered, and `presentation.html?lang=ar` opens it in Arabic). Double-click to open; arrow keys move between slides. |
| [`viewer.html`](viewer.html) | The kitchen in 3D. Double-click to open; it needs no internet. It has Orbit and Walk modes (W A S D, or the ▲▼ pad on a phone), the Cooking, Daytime and Evening scenes, the shell On / Cut / Off, and nine saved views. The **EN / عربي** switch in the title card changes the whole interface. |
| [`renders/`](renders/) | Twelve Cycles renders, 1920 × 1200 (list below). |
| [`plan.pdf`](plan.pdf) / [`plan.png`](plan.png) | The dimensioned plan at 1:25. It shows the walkways, the work triangle, the landing zones, every door and appliance swing, the path from door 4 to door H, the beams (dashed), the sight-line proof from door H and the checker results. |

## Every file

### Model
| File | Contents |
|---|---|
| `kitchen-design.glb` | The owner's shell plus the whole kitchen: 464 named elements under `KITCHEN_design`, with real colours and textures. The shell meshes are byte-identical to `base-shell.glb`; this is checked. |
| `kitchen-design.usdz` | For Apple devices (AR Quick Look). The root layer references the owner's `base-shell.usda` **unchanged**, copied out of `base-shell.usdz` with the same SHA-256, plus the kitchen layer. Pixar's validators report 0 errors. The proof is in `tools/_build/usdz_proof.json`. |

### Drawings
| File | Contents |
|---|---|
| `plan.pdf`, `plan.png` | Floor plan, 1:25 (see above). |
| `elevations.pdf` | One dimensioned elevation of each wall, plus the island. Each shows the 2.35 line, the windows, B4, the hood and duct, and the service points. The single sheets are in `drawings/elevation-1..4.png`. |
| `tile-layout.pdf`, `tile-layout.png` | Floor and wall tiles with every joint, the grout, the book-matching and the quantities (+10%). The Tile 1 size is marked ASSUMED. |
| `lighting-plan.pdf`, `drawings/lighting-plan.png` | Every fitting, coloured by circuit, with the schedule and the scenes. |
| `materials-board.png` | All 16 finishes, next to three renders. |

### Documents
| File | Contents |
|---|---|
| `concept.md` | The story and the psychology behind each main choice, the three directions and why this one won, and the owner's second round (the video and the 1W bench). |
| `materials.md` | Every material and colour, with its code, finish, type of supplier, where it goes and its relative cost. |
| `lighting-plan.md` | Circuits L1 to L12 with position, height, colour temperature, CRI and beam angle; the three scenes; control and wiring. |
| `cabinet-schedule.md` | Every unit with width × height × depth, front, finish, hardware, hinge side and contents, plus the fillers, panels and worktops. There are 25 carcasses in standard widths. |
| `compliance-report.md` | All 57 checks with measured values, mapped to HARD-RULES 1 to 8, the ergonomic rules and the owner's decisions; how the shell is proven unchanged; the open assumptions. |
| `00-brief-audit.md` | Step 0: what each source file says and where the sources disagree. |
| `directions/` | The three first directions (A, B, C), as images, with their README. |

### Renders (`renders/`, Blender Cycles)
| # | File | View |
|---|---|---|
| 1 | `01-door4.png` | Entering from door 4 |
| 2 | `02-door-h.png` | From door H: the lantern screen hides the hob and the sink |
| 3 | `03-island.png` | The island close-up (also the hero image) |
| 4 | `04-window-wall.png` | The window wall as the owner sees it: hob on the left, the big window, the cupboards over the slot window |
| 5 | `05-far-end.png` | The far end: larder, coffee corner, both fridges |
| 6 | `06-cutaway.png` | Top-down cutaway |
| 7 | `07-evening.png` | The main view in the Evening scene |
| 8 | `08-detail.png`, `08b-detail.png` | The signature details: the island slab floating over its line of light, and the lit niche in the kitchen face of the lantern screen |
| 9 | `09-cooking.png` | The hearth: hob, plaster hood, open stone shelves |
| 10 | `10-oblique.png` | Bird's-eye overview, with the shell cut |
| 11 | `11-bench.png` | The owner's bench sofa at 1W |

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
.venv-blender/Scripts/python render_blender.py final 01-door4 02-door-h 03-island 04-window-wall 05-far-end 06-cutaway 07-evening 08-detail 08b-detail 09-cooking 10-oblique 11-bench
py -3.14 build_viewer.py                          # viewer.html (everything inlined)
py -3.14 build_presentation.py                    # presentation.html (everything inlined)
```

The design lives in one place, `tools/_build/design.json`, which `build_design.py` writes. The model, the checks, the drawings, the documents, the viewer and the presentation are all generated from it, so they always agree.

## Still to confirm on site

1. The gas point along the window wall. It is drawn at d 1.80; anywhere from 1.70 to 2.20 works, and the hob, hood and shelves move with it.
2. The duct hole's diameter and position. It is drawn as Ø 125 at 2.50.
3. The water heater's model and size. It is drawn up to 60 L.
4. The pipe chase on the hall wall. It was read from the video at about w 3.3 to 3.5.
5. The two fridges' models. The housing allows about 70 × 72 × 175 and 75 × 75 × 185.
6. The size of Tile 1. It is assumed to be 60 × 120, and the supplier must also confirm the book-matching.
7. The bench's exact position at 1W, and the keypad positions.
