"""
Quick 3D view for Phase 1: a cut-away "doll's house" perspective of each concept (walls cut at 2.45 m,
ceiling off), drawn with matplotlib from the same element list as the GLB. Not a render - a massing check.
Output: design/01-concepts/<slug>/view-3d.png
"""
from __future__ import annotations
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import trimesh
from shapely.geometry import Polygon

import ksite
import concepts as C
from build_concepts import mats_for, OUT, SLUG

CUT = 2.45
SKIP = ("_cord", "_canopy", "light_spot", "hood_duct")


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def wall_boxes():
    B = []   # (d0, d1, w0, w1, z0, z1, colour)
    wb, ws = ksite.WINDOW_BIG, ksite.WINDOW_SLOT
    # window wall: below sills full length, above with the two openings left open
    B.append((-0.24, 7.50, -0.24, 0.0, 0.0, 1.00))
    for a, b in ((-0.24, wb["d0"]), (wb["d1"], ws["d0"]), (ws["d1"], 7.50)):
        B.append((a, b, -0.24, 0.0, 1.00, CUT))
    B.append((ws["d0"], ws["d1"], -0.24, 0.0, ws["head"], CUT))
    B.append((-0.24, 0.0, 0.0, 4.29, 0.0, CUT))              # hall-side wall
    B.append((-0.12, 0.30, 4.19, 4.26, 0.0, CUT))            # door H jamb
    B.append((7.26, 7.50, -0.24, 4.26, 0.0, CUT))            # end wall
    low = 0.25                                               # near walls cut low so the room can be seen
    B.append((0.18, 5.37, 5.55, 5.79, 0.0, low))             # sitting-room wall
    B.append((5.25, 5.49, 4.19, 4.34, 0.0, low))             # door 4 jamb
    B.append((5.37, 7.50, 4.02, 4.26, 0.0, low))             # lobby wall
    return B


def faces_of(mesh, rgb, light, emissive=False, alpha=1.0, max_edge=0.45):
    v, f = trimesh.remesh.subdivide_to_size(mesh.vertices, mesh.faces, max_edge=max_edge)
    m = trimesh.Trimesh(v, f, process=False)
    tri = m.vertices[m.faces]
    # plot frame: x = d, y = -w (north), z
    tri = tri.copy()
    tri[:, :, 1] *= -1
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    if emissive:
        shade = np.ones(len(n)) * 1.05
    else:
        shade = 0.50 + 0.38 * np.clip(n @ light[0], 0, None) + 0.17 * np.clip(n @ light[1], 0, None)
    cols = np.clip(rgb[None, :] * shade[:, None], 0, 1)
    cols = np.c_[cols, np.full(len(cols), alpha)]
    return tri, cols


def draw(key):
    E = C.CONCEPTS[key]()
    mats = mats_for(key)
    shell = C.PALETTES[key]["shell"]
    light = [np.array([-0.35, -0.55, 0.76]), np.array([0.5, 0.6, 0.62])]
    light = [l / np.linalg.norm(l) for l in light]
    T, K = [], []
    # floor in 0.5 m tiles (helps depth sorting)
    floor = Polygon(ksite.OUTLINE)
    for d in np.arange(0, 7.26, 0.6):
        for w in np.arange(0, 5.55, 0.6):
            cell = floor.intersection(Polygon([(d, w), (d + 0.6, w), (d + 0.6, w + 0.6), (d, w + 0.6)]))
            if cell.is_empty or cell.area < 1e-4:
                continue
            for g in getattr(cell, "geoms", [cell]):
                xy = np.asarray(g.exterior.coords)[:-1]
                T.append(np.c_[xy[:, 0], -xy[:, 1], np.zeros(len(xy))])
                base = hex_rgb(shell["floor"]) * (0.93 + 0.04 * (((int(d / 0.6) + int(w / 0.6)) % 2)))
                K.append(np.r_[np.clip(base, 0, 1), 1.0])
    for (d0, d1, w0, w1, z0, z1) in wall_boxes():
        m = trimesh.creation.box(extents=[d1 - d0, w1 - w0, z1 - z0],
                                 transform=trimesh.transformations.translation_matrix([(d0 + d1) / 2, (w0 + w1) / 2, (z0 + z1) / 2]))
        t, c = faces_of(m, hex_rgb(shell["wall"]), light)
        T += list(t)
        K += list(c)
    # B4, see-through
    b = ksite.BEAMS["B4"]
    m = trimesh.creation.box(extents=[b[1] - b[0], b[3] - b[2], 0.40],
                             transform=trimesh.transformations.translation_matrix([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, 3.0]))
    t, c = faces_of(m, hex_rgb(shell["beam"]) * 0.92, light, alpha=0.45)
    T += list(t)
    K += list(c)
    for e in E:
        if any(s in e.name for s in SKIP):
            continue
        spec = mats[e.mat]
        rgb = hex_rgb(spec["hex"])
        em = "emissive" in spec and e.mat in ("led",)
        if e.mat == "appliance_glass":
            rgb = rgb * 1.6 + 0.05
        t, c = faces_of(e.mesh_local(), rgb, light, emissive=em)
        T += list(t)
        K += list(c)
    fig = plt.figure(figsize=(12, 8.2), dpi=170)
    fig.patch.set_facecolor("#F6F2EC")
    ax = fig.add_axes([0, 0, 1, 1], projection="3d")
    ax.set_facecolor("#F6F2EC")
    pc = Poly3DCollection(T, facecolors=K, edgecolors=K, linewidths=0.15, zsort="average")
    ax.add_collection3d(pc)
    ax.set_xlim(-0.3, 7.6)
    ax.set_ylim(-5.9, 0.3)
    ax.set_zlim(0, 3.2)
    ax.set_box_aspect((7.9, 6.2, 3.2))
    ax.set_proj_type("persp", focal_length=0.42)
    ax.view_init(elev=38, azim=-98)
    ax.set_axis_off()
    ax.dist = 7
    try:
        ax.set_box_aspect((7.9, 6.2, 3.2), zoom=1.32)
    except TypeError:
        pass
    P = C.PALETTES[key]
    fig.text(0.02, 0.965, f"Concept {key} · {P['name']}", fontsize=15, weight="bold", color="#2E2924", va="top")
    fig.text(0.02, 0.925, "Quick 3D massing view from the sitting-room side, looking at the window wall "
             "(walls cut at 2.45 m, ceiling removed). Not a render.", fontsize=8.5, color="#5C544B", va="top")
    out = OUT / SLUG[key] / "view-3d.png"
    fig.savefig(out, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", out, len(T), "faces")


if __name__ == "__main__":
    for k in sys.argv[1:] or ["A", "B", "C"]:
        draw(k)
