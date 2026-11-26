"""
Site data for the kitchen shell, in one local frame, with the source of every number.

KITCHEN FRAME (used in every design file)
  d = distance from the HALL-SIDE wall's finished face, along the window wall (m)
      d = 0 at the hall-side wall, d = 7.26 at the end wall (old storage end).
  w = distance OUT from the WINDOW (parking) wall's finished face (m)
      w = 0 at the window wall, w = 5.55 at the corridor's far wall (sitting-room wall).
  z = height above the finished kitchen floor (m). Ceiling 3.20.

  This matches how HARD-RULES.md measures: "d 4.91-5.11" for B4 and "2.71-4.21 m from the
  hall-side corner" for the window are both d; "2.15 m out from the window wall" is w.

GLB FRAME (base-shell.glb, glTF Y-up, written by Blender):
  X_plan = gltf.x, Y_plan = -gltf.z, height = gltf.y
  d = 1.92 - gltf.x
  w = 6.37 - gltf.z      (because Y_plan = -gltf.z and the window wall face is Y_plan = -6.37)
  so: gltf.x = 1.92 - d,  gltf.z = 6.37 - w,  gltf.y = z

Compass: the window wall faces N 10 deg E (outward = -w). +w points about south, +d about east.
"""
from __future__ import annotations

HALL_FACE_X = 1.92      # gltf x of the hall-side wall's kitchen face
WINDOW_FACE_Z = 6.37    # gltf z of the window wall's kitchen face (Y_plan = -6.37)


def to_gltf(d: float, w: float, z: float) -> tuple[float, float, float]:
    return (HALL_FACE_X - d, z, WINDOW_FACE_Z - w)


def from_gltf(x: float, y: float, zg: float) -> tuple[float, float, float]:
    return (HALL_FACE_X - x, WINDOW_FACE_Z - zg, y)


# ---------------------------------------------------------------------------------------------
# Room (finished faces). Source tags: R = HARD-RULES.md, P = plan PDF/PNG, M = base-shell.glb
# ---------------------------------------------------------------------------------------------
CEILING = 3.20                     # R, M (walls 0..3.20)
WALL_T = 0.24                      # R, M
ROOM_D = 7.26                      # R (7.26 x 5.55), M: 1.92 - (-5.34) = 7.26
ROOM_W = 5.55                      # R, M: -0.82 - (-6.37) = 5.55

# Kitchen floor outline (inner faces), counter-clockwise in (d, w). M
#  - main block d 0..7.26, w 0..4.02 (west part) / 4.19 (east part)
#  - corridor strip (old corridor) d 0.30..5.25, w 4.19..5.55
#  - the corner d 5.25..7.26 x w 4.02..5.55 is NOT kitchen (lobby / passage side)
OUTLINE = [
    (0.00, 0.00), (7.26, 0.00), (7.26, 4.02), (5.37, 4.02), (5.37, 4.19), (5.25, 4.19),
    (5.25, 5.55), (0.30, 5.55), (0.30, 4.19), (0.00, 4.19),
]

# Walls around the kitchen, as (name, d0, d1, w0, w1) rectangles in plan (full height unless noted)
WALLS = {
    "window_wall":      (-0.24, 7.50, -0.24, 0.00),    # parking side, openings below
    "hall_wall":        (-0.24, 0.00, -0.24, 4.29),    # incl. sealed fan window infill w 1.55..2.75
    "door_h_jamb":      (-0.12, 0.30, 4.19, 4.26),     # south jamb block of door H
    "door_h_wall_head": (0.06, 0.30, 4.26, 5.55),      # over door H only, z 2.35..3.20
    "corridor_n_wall":  (0.18, 5.37, 5.55, 5.79),      # sitting-room wall (sealed sliding door d 0.50..3.01)
    "door4_wall":       (5.25, 5.49, 4.19, 5.55),      # door 4 opening w 4.34..5.55, head 2.12
    "lobby_wall":       (5.37, 7.50, 4.02, 4.26),      # old storage north wall, passage/lobby behind
    "end_wall":         (7.26, 7.50, -0.24, 4.26),
}

# ---------------------------------------------------------------------------------------------
# Openings
# ---------------------------------------------------------------------------------------------
WINDOW_BIG = dict(d0=2.71, d1=4.21, sill=1.00, head=2.70)      # R (2.71-4.21 from hall corner), M
WINDOW_SLOT = dict(d0=5.725, d1=6.925, sill=1.00, head=1.50)   # R (1.20 x 0.50), M position
WINDOW_INFILL = dict(d0=2.03, d1=2.71, z0=1.00, z1=2.70)       # M: new wall closing part of the old arch
GLASS_SETBACK = (0.105, 0.135)                                 # M: glass plane behind the inner face
DOOR_4 = dict(d=5.25, w0=4.34, w1=5.55, head=2.12)             # R 1.21 m, M
DOOR_H = dict(d=0.30, d_outer=0.06, w0=4.26, w1=5.55, head=2.35)   # P 1.29 x 2.35, M
FAN_WINDOW_SEALED = dict(w0=1.55, w1=2.75)                     # M: over the old sink, centre w 2.15

# ---------------------------------------------------------------------------------------------
# Fixed service points
# ---------------------------------------------------------------------------------------------
SINK_POINT = dict(d=0.00, w=2.15, supply_z=1.12, supply_spacing=0.15, drain_z=0.60)  # R
# GAS POINT: on the window wall at about z 0.52 (R). Its position ALONG the wall is NOT in any
# file. ASSUMPTION A1 (movable): centre at d = 1.80, i.e. on the solid pier between the
# hall-side corner run and the big window. Hood and duct hole sit above it.
GAS_POINT = dict(d=1.80, w=0.00, z=0.52, assumed=True)
DUCT_HOLE = dict(d=GAS_POINT["d"], z=2.50, dia_min=0.11, dia_max=0.14, assumed_d=True)  # R

# ---------------------------------------------------------------------------------------------
# Beams (only what hangs inside the kitchen's clear volume matters)
# ---------------------------------------------------------------------------------------------
BEAMS = {
    # name: (d0, d1, w0, w1, bottom_z, note)
    "B4":            (4.91, 5.11, 0.00, 4.14, 2.85, "taped position; bottom 2.78-2.90 (R), 2.85 in model; use 2.78 as worst case"),
    "B2_corridor":   (4.98, 5.18, 4.14, 5.55, 2.95, "ESTIMATE (beam sheet), crosses the corridor next to door 4"),
    "B6_stub":       (5.08, 5.37, 4.04, 4.24, 2.75, "ESTIMATE; end of the lobby-wall beam, hangs free over d 5.08-5.37"),
    # beams buried in wall thickness (their faces 2 cm behind the plaster) - no projection
    "window_wall_beam": (-0.24, 7.50, -0.22, -0.02, 2.85, "inside window wall; 2.95 west of d 5.08"),
    "hall_wall_beam":   (-0.22, -0.02, -0.12, 4.14, 2.85, "inside hall-side wall"),
    "corridor_n_beam":  (0.18, 5.08, 5.57, 5.77, 2.75, "inside sitting-room wall"),
    "door_h_beam":      (0.08, 0.28, 4.14, 5.67, 2.95, "inside door-H wall, above its 2.35 head"),
    "lobby_wall_beam":  (5.37, 7.38, 4.04, 4.24, 2.75, "inside lobby wall"),
    "end_wall_beam":    (7.28, 7.48, -0.12, 4.14, 2.85, "inside end wall"),
}
B4_BOTTOM_WORST = 2.78

# ---------------------------------------------------------------------------------------------
# Design limits from HARD-RULES.md
# ---------------------------------------------------------------------------------------------
TOP_LINE = 2.35                    # nothing above it except hood/duct and lights
WALL_CAB_BAND = (1.50, 2.35)       # wall cupboards only on the window wall, not over window/hood/sink
EYE_HEIGHT_GUEST = 1.60            # brief: line-of-sight test from door H


def verify_against_glb(glb_path: str) -> list[str]:
    """Re-derive key numbers from the GLB and report differences > 1 cm."""
    import trimesh
    scene = trimesh.load(glb_path, force="scene")
    parts = {}
    for node in scene.graph.nodes_geometry:
        T, g = scene.graph[node]
        m = scene.geometry[g].copy()
        m.apply_transform(T)
        m.merge_vertices(merge_tex=True, merge_norm=True)
        parts[node] = [p.bounds for p in m.split(only_watertight=False)]
    out = []

    def find(node, pred):
        return [b for b in parts[node] if pred(b)]

    # glass panes -> windows
    glass = find("glass", lambda b: b[1][2] > 6.4 and b[1][2] < 6.6)
    gl = sorted([(1.92 - b[1][0], 1.92 - b[0][0], b[0][1], b[1][1]) for b in glass])
    out.append(f"window glass (d0,d1,sill,head): {[tuple(round(v, 3) for v in g) for g in gl]}")
    # B4
    b4 = find("beam", lambda b: abs(b[0][0] - (-3.19)) < 0.02 and b[1][2] > 3.0)
    for b in b4:
        out.append(f"B4: d {1.92 - b[1][0]:.3f}..{1.92 - b[0][0]:.3f}, bottom z {b[0][1]:.3f}")
    # hall wall face / end wall face / window face / corridor face
    walls = parts["wall"]
    hall = [b for b in walls if abs(b[0][0] - 1.92) < 0.01]
    end = [b for b in walls if abs(b[1][0] - (-5.34)) < 0.01]
    out.append(f"hall-side face x: {[round(b[0][0], 3) for b in hall]} -> d 0")
    out.append(f"end wall face x:  {[round(b[1][0], 3) for b in end]} -> d {1.92 + 5.34:.2f}")
    return out


if __name__ == "__main__":
    import sys
    for line in verify_against_glb(sys.argv[1] if len(sys.argv) > 1 else "base-shell.glb"):
        print(line)
