# Ground-floor renovation: the base shell and its hard rules (2026-11-19)

This pack is the agreed renovation (the base, as of snapshot N-115) with **everything fitted taken out**: no cabinets,
appliances, worktops, island, AC box, lowered ceiling or door leaves. What is left is the building itself: walls,
ceiling beams, columns, floors, and the window and door openings.

## What is in the pack

| File | What it is |
|---|---|
| `base-shell.usdz` | The 3D shell. Opens on a Mac (Preview), iPhone or iPad (tap it in Files for 3D and AR). |
| `base-shell.glb` | The same 3D for Windows, Android, Blender, SketchUp and most 3D viewers. |
| `base-shell-plan.pdf` / `.png` | The measured floor plan, every size written on it. |
| `base-shell-cutaway.png` | The kitchen seen from above, cut at 2.45 m (beams and upper walls removed). |
| `base-shell-with-beams.png` | The same view cut higher, so beam B4 across the kitchen shows. |
| `HARD-RULES.md` | This file. |

Units are metres. Ceiling 3.20 m. Walls 24 cm (20 cm block plus plaster both sides). Sizes are clear, between finished faces.
Colours: grey = existing wall, off-white = new wall or infill, teal = glass, darker grey bars = beams.

## 1. The building: fixed, do not change

**Walls demolished (agreed):**
- Wall 1, kitchen / storage, and wall 2, kitchen / corridor: storage, kitchen and corridor are **one kitchen, 7.26 × 5.55 m overall**.
- Wall 6, the sitting room's two-window wall to the big hall.
- Wall 12, beside the washbasin arch (cut to widen the arch).
- Walls 1 and 6 need an engineer's approval first; wall 6 needs temporary support and a new beam specified before it comes down (the floor above stands on it).

**Sealed:** the 2.51 m aluminium sliding door between the corridor and the sitting room; the old fan window over the sink (it now faces the indoor hall).

**Kept:** door 4 (the kitchen's house door, flush with the passage, 1.21 m); door H (the serving door from the kitchen to the big hall); door 5 stays a doorless opening.

**Big hall:** enclosed; the farm and parking sides are glass, the washing side is a wall; the gap by the kitchen front is filled with floor; the sitting room's corner is joined to the middle pillar by a full-height wall.

**Kitchen windows (parking-side wall, faces N 10° E, no direct sun Oct-Feb):**
- One window **1.50 × 1.70 m**, sill 1.00, head 2.70, at 2.71-4.21 m from the hall-side corner.
- One slot window **1.20 × 0.50 m**, sill 1.00, head 1.50, in the old end-bay opening; the rest of that opening is infilled.

**Beams (do not cut, notch or hide anything inside a beam):**
- **B4 across the kitchen is taped:** d 4.91-5.11 (2.15 m from the end wall to its near edge), 20 cm wide; its bottom is worked out at 2.78-2.90 m (not taped).
- The other beams are **estimates** from the first floor's beam sheet: B2 20 × 40, B4/B5 20 × 50, B6 20 × 60 cm, hanging 0.25 / 0.35 / 0.45 m below the 3.20 ceiling. Tape a beam before relying on it.
- **There is no beam along old wall 2** over the kitchen (owner, N-96).
- Every door, window and arch head sits below the beam over it.

**Room sizes (clear):** sitting room 4.95 × 3.93; washbasin room 2.35 × 1.57; WC 2.36 × 1.57; passage 1.27 wide.

## 2. Fixed service points: design around them

- **Sink water point:** on the hall-side wall, **2.15 m out from the window wall**. Two wall points 15 cm apart at 1.12 m high; drain at 0.60 m. The sink stays on it.
- **Gas point:** on the parking (window) wall, at about 0.52 m high. **The cooker and hood stay on it.**
- **Hood duct hole:** above the gas point, centre 2.50 m high, 11-14 cm wide (taped). The hood exhausts through it.

## 3. Hard rules for any kitchen design on this shell

1. The sink stays on its water point; the cooker and hood stay on the gas point.
2. Door 4 and door H stay. Whatever stands beside H must screen the hob and sink from guests in the hall.
3. **An island in the middle, never a peninsula.**
4. **No small room inside the kitchen** (no walk-in pantry), and not "360 degrees surrounded by cabinets": the right amount of cabinets, balanced against looks; the kitchen must feel comfortable, never tight.
5. High storage only for rarely used things. **Nothing stands above the 2.35 m line** of the cupboards; tall units stop at 2.35, not up to the beam.
6. Wall cupboards (1.50-2.35) are allowed on the window wall, but **nothing over the window, the hood or the sink**.
7. Nothing is cut into a beam; anything that passes a beam (duct, ceiling) goes under it.
8. Nothing may project into the passage on the passage side.

## 4. Where the numbers come from

The 2015 permit drawings for every wall they show; the owner's tape measures (2026-11-13 and 2026-11-14), which win where taken; the 2026 scans only for what the drawings do not show. Full reasons: `plans/decisions.md`; sources and every change since: `plans/base/README.md`.

Rebuild this pack from the project (run in `plans/`): `python3 source/tools/build_model.py shell exports/2026-11-19-base-shell/base-shell`.
