# Kitchen Design · North Lantern

Interior design of a ground-floor kitchen renovation by **Almouyad Alsarmi** (المؤيد الصارمي): from the measured shell of the house to a full 3D model, photo-real renders, dimensioned drawings and an owner presentation in English and Arabic.

The final design, **North Lantern**, turns a north-facing kitchen into a lantern: warm taupe and cream, a warm stone, travertine and thin bronze lines, with light that seems to come out of the furniture itself. Every hard rule of the building is checked by script on the model (51 pass, 0 fail).

## Open these first

| File | What it is |
|---|---|
| [`claude-design/presentation.html`](claude-design/presentation.html) | The design story as slides, English or Arabic. Download and double-click. |
| [`claude-design/viewer.html`](claude-design/viewer.html) | The kitchen in 3D (orbit and walk modes, day / evening scenes). Works offline. |
| [`claude-design/renders-photo/`](claude-design/renders-photo) | Fourteen photo-real views. |
| [`claude-design/plan.pdf`](claude-design/plan.pdf) | Dimensioned floor plan at 1:25. |
| [`claude-design/README.md`](claude-design/README.md) | Full list of every file in the final design. |

> GitHub shows `.html` files as code. To view the presentation or the 3D viewer, download the repository (green **Code** button → **Download ZIP**) and open the file in your browser.

## Folder structure

```
Kitchen design/
├── HARD-RULES.md            the building's fixed facts and rules (walls, beams, openings, services)
├── CLAUDE-DESIGN-BRIEF.md   the design brief
├── base-shell.*             the measured empty shell: 3D (.glb, .usdz), plan and cutaway views
├── Save.mp4                 the owner's site video
├── WhatsApp Image *.jpeg    the owner's reference photos
├── design/                  first design round: site audit, three concepts, owner updates
└── claude-design/           final design (North Lantern)
    ├── presentation.html, viewer.html
    ├── renders/, renders-photo/, drawings/, directions/
    ├── plan, elevations, tile layout, lighting plan (PDF / PNG)
    ├── kitchen-design.glb / .usdz
    ├── concept.md, materials.md, cabinet-schedule.md, lighting-plan.md, compliance-report.md
    └── tools/               Python + Blender scripts that build, check and render the design
```

## Rebuild the design

The model, drawings and renders are made by the scripts in `claude-design/tools/`:

- **Python 3** with the packages the scripts import, in a virtual environment at `claude-design/tools/.venv-blender` (`bpy` for Blender, plus `usd-core` for the USDZ export).
- **Node.js** for the viewer build: `cd claude-design/tools && npm ci`.
- `check_rules.py` re-runs every rule check on the model.

## Media files (Git LFS)

Video and 3D files (`.mp4`, `.glb`, `.usdz`) are stored with [Git LFS](https://git-lfs.com). Install it before cloning to get the real files:

```bash
git lfs install
git clone https://github.com/CodK7/kitchen-design.git
```

## Contact

**Almouyad Alsarmi** · Programmer · Izki, Ad Dakhiliyah, Sultanate of Oman  
+968 9595 1205 · oman2012e@gmail.com

## Rights

© 2026 Almouyad Alsarmi. All rights reserved.  
Shared to view as a portfolio. Do not reuse or republish the design, drawings or renders without written permission.
