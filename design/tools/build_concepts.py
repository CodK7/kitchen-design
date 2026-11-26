"""
Phase 1 build: for each concept write  design/01-concepts/<slug>/
   <slug>.glb        concept furniture only, in the shell's glTF frame (load together with base-shell.glb)
   plan.png / .svg   dimensioned plan sketch (owner's orientation: window wall at the bottom, hall on the right)
   palette.png       swatches with HEX / NCS
   lights.json       light positions for the 3D views
   checks.json       quick rule checks
Run:  py build_concepts.py [A B C]
"""
from __future__ import annotations
import json
import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Arc, Circle, Rectangle, FancyBboxPatch
from matplotlib.lines import Line2D
from shapely.geometry import Polygon, MultiPolygon, LineString, box as sbox

import ksite
import kgeom
import kcheck
import concepts as C

DESIGN = Path(__file__).resolve().parents[1]
OUT = DESIGN / "01-concepts"
SLUG = {"A": "A-quiet-stone", "B": "B-clay-house", "C": "C-evening-walnut"}
INK = "#2E2924"
DIM = "#5C544B"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "svg.fonttype": "none"})


def mats_for(key):
    m = dict(C.COMMON_MATS)
    m.update(C.PALETTES[key]["mats"])
    return m


def lighten(hexc, f):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    return f"#{r:02X}{g:02X}{b:02X}"


def polys(geom):
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    if isinstance(geom, Polygon):
        return [geom]
    return [g for g in getattr(geom, "geoms", []) if isinstance(g, Polygon)]


def add_poly(ax, geom, **kw):
    for p in polys(geom):
        ax.add_patch(MPoly(np.asarray(p.exterior.coords), closed=True, **kw))
        for hole in p.interiors:
            ax.add_patch(MPoly(np.asarray(hole.coords), closed=True, fc="white", ec=kw.get("ec", INK), lw=kw.get("lw", 0.5),
                               zorder=kw.get("zorder", 1) + 0.01))


def dim(ax, p0, p1, off, text=None, fs=6.0, color=DIM, z=20, ext=True):
    """Dimension line between plan points p0, p1 (d, w), pushed sideways by `off` metres."""
    (d0, w0), (d1, w1) = p0, p1
    L = math.hypot(d1 - d0, w1 - w0)
    if L < 1e-6:
        return
    nd, nw = -(w1 - w0) / L, (d1 - d0) / L
    q0 = (d0 + nd * off, w0 + nw * off)
    q1 = (d1 + nd * off, w1 + nw * off)
    ax.annotate("", xy=q1, xytext=q0, zorder=z,
                arrowprops=dict(arrowstyle="|-|,widthA=0.18,widthB=0.18", lw=0.45, color=color, shrinkA=0, shrinkB=0))
    if ext and abs(off) > 0.02:
        for p, q in ((p0, q0), (p1, q1)):
            ax.plot([p[0] + nd * 0.03 * np.sign(off), q[0] + nd * 0.04 * np.sign(off)],
                    [p[1] + nw * 0.03 * np.sign(off), q[1] + nw * 0.04 * np.sign(off)], color=color, lw=0.3, zorder=z)
    txt = text if text is not None else f"{L:.2f}"
    horiz = abs(w1 - w0) < 1e-6
    mx, my = (q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2
    if horiz:
        ax.text(mx, my + 0.05, txt, ha="center", va="bottom", fontsize=fs, color=color, zorder=z,
                bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    else:
        ax.text(mx - 0.05, my, txt, ha="center", va="center", rotation=90, fontsize=fs, color=color, zorder=z,
                bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))


LABELS = [("fridge", "FRIDGE"), ("freezer", "FREEZER"), ("_bin", "BIN"), ("_sink", "SINK"), ("_dw", "DW"),
          ("_oven", "OVEN\nCOMBI"), ("larder", "LARDER"), ("spice", "SPICE"), ("niche_base", "NICHE")]


def draw_shell(ax, shell_cols):
    # floor
    add_poly(ax, Polygon(ksite.OUTLINE), fc=lighten(shell_cols["floor"], 0.55), ec="none", zorder=0)
    # walls (solid), with openings cut
    wall_fc = "#7A736B"
    cuts = {
        "window_wall": [sbox(ksite.WINDOW_BIG["d0"], -0.30, ksite.WINDOW_BIG["d1"], 0.0),
                        sbox(ksite.WINDOW_SLOT["d0"], -0.30, ksite.WINDOW_SLOT["d1"], 0.0)],
        "door4_wall": [sbox(5.24, ksite.DOOR_4["w0"], 5.50, ksite.DOOR_4["w1"])],
    }
    for name, (d0, d1, w0, w1) in ksite.WALLS.items():
        if name == "door_h_wall_head":
            ax.add_patch(Rectangle((d0, w0), d1 - d0, w1 - w0, fc="none", ec=INK, lw=0.4, ls=(0, (3, 2)), zorder=2))
            continue
        g = sbox(d0, w0, d1, w1)
        for c in cuts.get(name, []):
            g = g.difference(c)
        add_poly(ax, g, fc=wall_fc, ec=INK, lw=0.5, zorder=2)
    # glass lines in the windows
    for wdw in (ksite.WINDOW_BIG, ksite.WINDOW_SLOT):
        for w in (-0.105, -0.135):
            ax.plot([wdw["d0"], wdw["d1"]], [w, w], color="#5A7F95", lw=0.6, zorder=3)
        ax.plot([wdw["d0"], wdw["d1"]], [0, 0], color=INK, lw=0.3, zorder=3)
    # sealed fan window infill over the sink (new wall)
    ax.add_patch(Rectangle((-0.24, ksite.FAN_WINDOW_SEALED["w0"]), 0.24, 1.20, fc="#A39B91", ec=INK, lw=0.4, zorder=2.5))
    # beams (dashed, above)
    for bn, (b0, b1, c0, c1, bottom, _) in kcheck.BEAMS_IN_ROOM.items():
        ax.add_patch(Rectangle((b0, c0), b1 - b0, c1 - c0, fc="none", ec="#8E3B2E", lw=0.7, ls=(0, (6, 3)), zorder=12))
    ax.text(5.01, 2.07 + 1.9, "B4 over · bottom 2.78–2.90", rotation=90, ha="center", va="center", fontsize=5.5,
            color="#8E3B2E", zorder=12, bbox=dict(fc="white", ec="none", pad=0.3, alpha=0.8))
    # door swings (leaf type unknown -> zone drawn)
    ax.add_patch(Arc((0.30, 5.55), 2 * 1.29, 2 * 1.29, theta1=270, theta2=360, color=INK, lw=0.4, ls=(0, (2, 2)), zorder=6))
    ax.plot([0.30, 0.30 + 1.29], [5.55, 5.55], color=INK, lw=0.0)
    ax.add_patch(Arc((5.25, 5.55), 2 * 1.21, 2 * 1.21, theta1=180, theta2=270, color=INK, lw=0.4, ls=(0, (2, 2)), zorder=6))
    for zone in (kcheck.DOOR_H_ZONE, kcheck.DOOR_4_ZONE):
        add_poly(ax, zone, fc="#9DB4A0", ec="none", alpha=0.10, zorder=1)
    ax.text(0.95, 5.20, "door H\n1.29 · head 2.35", ha="center", va="center", fontsize=5.5, color=INK, zorder=6)
    ax.text(4.65, 5.20, "door 4\n1.21 · head 2.12", ha="center", va="center", fontsize=5.5, color=INK, zorder=6)
    # rooms around
    for txt, (d, w) in {"BIG HALL": (-0.85, 4.9), "PARKING (outside)": (4.95, -0.47), "LOBBY / PASSAGE": (6.30, 4.80),
                        "SITTING ROOM": (2.70, 6.05)}.items():
        ax.text(d, w, txt, ha="center", va="center", fontsize=6.5, color="#8A8178", style="italic",
                rotation=90 if txt == "BIG HALL" else 0, zorder=3)
    # service points
    ax.plot([0.04], [ksite.SINK_POINT["w"]], marker="o", ms=4.5, mfc="#2F6FA8", mec="white", mew=0.6, zorder=15)
    ax.plot([ksite.GAS_POINT["d"]], [0.04], marker="^", ms=5, mfc="#D07A1E", mec="white", mew=0.6, zorder=15)
    ax.plot([ksite.GAS_POINT["d"]], [-0.07], marker="o", ms=4, mfc="none", mec="#D07A1E", mew=0.8, zorder=15)


def draw_elements(ax, E, mats):
    zord = {"plinth": 1.5, "base": 3, "worktop": 4, "splash": 4.1, "tall": 4.5, "island": 4.5, "appliance": 5,
            "screen": 5.2, "furniture": 6, "panel": 3.5, "wallcab": 8, "hood": 8.5, "shelf": 8.2, "light": 9}
    order = sorted(E, key=lambda e: (zord.get(e.cat, 5), e.zrange()[1]))
    for i, e in enumerate(order):
        if not e.plan and "burner" not in e.name:
            continue
        fp = e.footprint()
        col = mats[e.mat]["hex"]
        z = zord.get(e.cat, 5) + i * 1e-4
        if e.cat in ("wallcab", "hood", "shelf"):
            add_poly(ax, fp, fc="none", ec=INK, lw=0.6, ls=(0, (4, 2)), zorder=z)
            continue
        if e.cat == "light":
            add_poly(ax, fp, fc="#FFF4D6", ec="#B08A3E", lw=0.5, ls=(0, (1, 1)), zorder=z, alpha=0.9)
            continue
        if "burner" in e.name:
            add_poly(ax, fp, fc="none", ec="#BBBBBB", lw=0.4, zorder=z + 0.1)
            continue
        if e.cat == "furniture":
            add_poly(ax, fp, fc=lighten(col, 0.25), ec=INK, lw=0.45, zorder=z)
            continue
        add_poly(ax, fp, fc=col, ec=INK, lw=0.55 if e.cat != "base" else 0.4, zorder=z)
        if e.cat == "tall" and fp.area > 0.08 and e.kind == "box":
            d0, w0, d1, w1 = fp.bounds
            ax.plot([d0, d1], [w0, w1], color=INK, lw=0.3, zorder=z + 0.05)
            ax.plot([d0, d1], [w1, w0], color=INK, lw=0.3, zorder=z + 0.05)
        if e.cat in ("base", "tall") and e.kind == "box":
            for k, lab in LABELS:
                if k in e.name and not e.name.endswith("_plinth"):
                    c = fp.centroid
                    d0, w0, d1, w1 = fp.bounds
                    rot = 90 if (w1 - w0) < (d1 - d0) * 0.9 and e.cat == "tall" and d0 < 0.1 else 0
                    rot = 0 if d0 < 0.1 else (90 if d0 > 6 else 0)
                    ax.text(c.x, c.y, lab, ha="center", va="center", fontsize=4.6, color=INK, zorder=11,
                            bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.75), rotation=rot)
                    break


def draw_los_fan(ax, los):
    for kind, colr in (("hob", "#C0392B"), ("sink", "#2F6FA8")):
        rays = los[kind]["rays"]
        rays = rays[rays[:, 7] > 0]
        if not len(rays):
            continue
        rng = np.random.default_rng(1)
        idx = rng.choice(len(rays), size=min(260, len(rays)), replace=False)
        for r in rays[idx]:
            o, h, vis = r[:3], r[3:6], r[6]
            # start where the ray enters through the door-H opening
            t = (0.06 - o[0]) / (h[0] - o[0]) if o[0] < 0.06 and h[0] != o[0] else 0.0
            sd, sw = o[0] + t * (h[0] - o[0]), o[1] + t * (h[1] - o[1])
            ax.plot([sd, h[0]], [sw, h[1]], color=colr if vis else "#E0A43A", lw=0.25 if not vis else 0.8,
                    alpha=0.35 if not vis else 0.9, zorder=13)


def draw_plan(key, E, data, checks, path_png, path_svg):
    P = C.PALETTES[key]
    mats = mats_for(key)
    fig = plt.figure(figsize=(14.0, 9.2))
    ax = fig.add_axes([0.02, 0.05, 0.70, 0.88])
    side = fig.add_axes([0.73, 0.05, 0.26, 0.88])
    side.axis("off")
    ax.set_aspect("equal")
    ax.set_xlim(8.15, -1.45)
    ax.set_ylim(-1.30, 6.45)
    ax.axis("off")
    draw_shell(ax, P["shell"])
    draw_elements(ax, E, mats)
    draw_los_fan(ax, data["los"])

    # work triangle
    S, H, F = data["S"], data["H"], data["F"]
    tri = [S, H, F, S]
    ax.plot([p[0] for p in tri], [p[1] for p in tri], color="#C0392B", lw=1.0, zorder=16)
    for p, lab in ((S, "S"), (H, "H"), (F, "F")):
        ax.plot(*p, marker="o", ms=3.5, color="#C0392B", zorder=16)
    for (a, b), nm in zip(((S, H), (H, F), (F, S)), ("sink-hob", "hob-fridge", "fridge-sink")):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        ax.text(m[0] + 0.10, m[1] + 0.08, f"{data['legs'][nm]:.2f}", fontsize=5.5, color="#C0392B", zorder=16,
                bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.8))
    # traffic path
    ax.annotate("", xy=kcheck.DOOR_H_C, xytext=kcheck.DOOR_4_C, zorder=16,
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color="#3D7A4A", ls=(0, (5, 3)), mutation_scale=9))
    ax.text(2.70, 4.98, "door 4 → door H path (0.90 band kept clear)", ha="center", va="bottom", fontsize=5.5,
            color="#3D7A4A", zorder=16)

    # dimensions: room
    W0 = -0.95
    chain = [0, ksite.WINDOW_BIG["d0"], ksite.WINDOW_BIG["d1"], ksite.WINDOW_SLOT["d0"], ksite.WINDOW_SLOT["d1"], 7.26]
    for a, b in zip(chain[:-1], chain[1:]):
        dim(ax, (a, -0.24), (b, -0.24), off=-(0.55), fs=5.5)
    dim(ax, (0, -0.24), (7.26, -0.24), off=-0.85, text="7.26", fs=6.5)
    dim(ax, (0, 0), (0, 5.55), off=1.05, text="5.55", fs=6.5)
    dim(ax, (0, 0), (0, ksite.SINK_POINT["w"]), off=0.62, text="2.15 water pt", fs=5.5)
    dim(ax, (7.26, 0), (7.26, 4.02), off=-0.45, text="4.02", fs=6.0)
    dim(ax, (0, -0.24), (ksite.GAS_POINT["d"], -0.24), off=-0.24, text=f"{ksite.GAS_POINT['d']:.2f} gas point (ASSUMED)",
        fs=5.2, color="#B0651A")

    # dimensions: island
    isl = data["island"]
    d0, w0, d1, w1 = isl.bounds
    dc = (d0 + d1) / 2 + 0.55
    cl = data["cl"]
    dim(ax, (dc, w0 - cl["window_side"]), (dc, w0), off=0, text=f"{cl['window_side']:.2f}", fs=5.8, color="#1F5E8C")
    dim(ax, (dc, w0), (dc, w1), off=0, text=f"{w1 - w0:.2f}", fs=5.8)
    wc = (w0 + w1) / 2 - 0.25
    dim(ax, (d0 - cl["hall_side"], wc), (d0, wc), off=0, text=f"{cl['hall_side']:.2f}", fs=5.8, color="#1F5E8C")
    dim(ax, (d0, w1 + 0.62), (d1, w1 + 0.62), off=0, text=f"{d1 - d0:.2f}", fs=5.8)
    if cl["west_side"] < 6:
        dim(ax, (d1, wc), (d1 + cl["west_side"], wc), off=0, text=f"{cl['west_side']:.2f}", fs=5.8, color="#1F5E8C")
    if cl["south_side"] < 6:
        dim(ax, (d0 + 0.30, w1), (d0 + 0.30, w1 + cl["south_side"]), off=0, text=f"{cl['south_side']:.2f}", fs=5.8,
            color="#1F5E8C")

    # north arrow (window wall faces N 10° E; north is down on the owner's plan)
    a = math.radians(10)
    base = (-0.85, 0.70)
    tip = (base[0] - 0.45 * math.sin(a), base[1] - 0.45 * math.cos(a))
    ax.annotate("", xy=tip, xytext=base, arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8, mutation_scale=8), zorder=20)
    ax.text(tip[0] - 0.02, tip[1] - 0.12, "N", ha="center", va="top", fontsize=7, weight="bold", color=INK)
    # scale bar
    for i in range(3):
        ax.add_patch(Rectangle((-0.30 - i * 0.5, -1.20), 0.5, 0.06, fc=INK if i % 2 == 0 else "white", ec=INK, lw=0.4))
    ax.text(-0.30 - 0.75, -1.08, "0      0.5      1.0      1.5 m", ha="center", va="bottom", fontsize=5)

    # side panel
    y = 0.99
    side.text(0, y, f"Concept {key}", fontsize=9, color=DIM, va="top", transform=side.transAxes)
    side.text(0, y - 0.035, P["name"], fontsize=17, color=INK, va="top", weight="bold", transform=side.transAxes)
    side.text(0, y - 0.085, "Plan sketch · metres · heights above finished floor", fontsize=6.5, color=DIM, va="top",
              transform=side.transAxes)
    y -= 0.13
    legend = [
        (Rectangle((0, 0), 1, 1, fc=mats.get("front_low", {"hex": "#ccc"})["hex"], ec=INK, lw=0.5), "base run 0.88 + worktop 0.91"),
        (Rectangle((0, 0), 1, 1, fc="white", ec=INK, lw=0.5, hatch="xx"), "tall unit, top 2.35"),
        (Rectangle((0, 0), 1, 1, fc="none", ec=INK, lw=0.6, ls=(0, (4, 2))), "above: wall cupboard 1.50-2.35 / hood / shelf"),
        (Rectangle((0, 0), 1, 1, fc="none", ec="#8E3B2E", lw=0.7, ls=(0, (6, 3))), "beam overhead (B4, B2, B6)"),
        (Line2D([0], [0], color="#C0392B", lw=1.0, marker="o", ms=3), "work triangle (centre-fronts)"),
        (Line2D([0], [0], color="#3D7A4A", lw=1.0, ls=(0, (5, 3))), "traffic path door 4 → door H"),
        (Line2D([0], [0], color="#E0A43A", lw=0.8, alpha=0.7), "sight lines from the big hall through door H,\n"
                                                                 "drawn to where they stop (sample)"),
        (Line2D([0], [0], marker="o", ms=5, mfc="#2F6FA8", mec="white", lw=0), "water point (fixed)"),
        (Line2D([0], [0], marker="^", ms=5, mfc="#D07A1E", mec="white", lw=0), "gas point · d 1.80 ASSUMED (A1)"),
        (Rectangle((0, 0), 1, 1, fc="#9DB4A0", alpha=0.25, ec="none"), "door swing zone kept clear"),
    ]
    side.legend([h for h, _ in legend], [t for _, t in legend], loc="upper left", bbox_to_anchor=(0, y + 0.01),
                frameon=False, fontsize=6.3, handlelength=2.2, borderaxespad=0)
    y -= 0.355
    side.text(0, y, "Key numbers", fontsize=9, weight="bold", color=INK, va="top", transform=side.transAxes)
    y -= 0.032
    cl = data["cl"]
    los = data["los"]
    rows = [
        ("Island", f"{d1 - d0:.2f} × {w1 - w0:.2f}, top 0.91" if key != "B" else f"{d1 - d0:.2f} × {w1 - w0:.2f} pill, top 0.91"),
        ("Aisle hob side / sink side", f"{cl['window_side']:.2f} / {cl['hall_side']:.2f}"),
        ("Clear south / west of island", f"{cl['south_side']:.2f} / {cl['west_side']:.2f}"),
        ("Triangle S-H / H-F / F-S", "{:.2f} / {:.2f} / {:.2f}  = {:.2f}".format(
            data['legs']['sink-hob'], data['legs']['hob-fridge'], data['legs']['fridge-sink'], data['total'])),
        ("Landing hob L / R", f"{data['hob_landing'][0]:.2f} / {data['hob_landing'][1]:.2f}+"),
        ("Landing sink N / S", f"{data['sink_landing'][0]:.2f} / {data['sink_landing'][1]:.2f}"),
        ("Stool knee overhang", f"{data['overhang']:.2f}"),
        ("Storage (usable, approx.)", f"{data['storage']:.1f} m³"),
        ("Hall sight lines to hob / sink", f"{los['hob']['visible']} of {los['hob']['pairs_through_door']} / "
                                          f"{los['sink']['visible']} of {los['sink']['pairs_through_door']} reach"),
    ]
    for k, v in rows:
        side.text(0, y, k, fontsize=6.4, color=DIM, va="top", transform=side.transAxes)
        side.text(0.52, y, v, fontsize=6.4, color=INK, va="top", transform=side.transAxes)
        y -= 0.024
    y -= 0.02
    npass = sum(c["status"] == "PASS" for c in checks)
    fails = [c for c in checks if c["status"] == "FAIL"]
    side.text(0, y, f"Quick checks: {npass} / {len(checks)} pass", fontsize=9, weight="bold",
              color="#2E7D4F" if not fails else "#B03A2E", va="top", transform=side.transAxes)
    y -= 0.03
    for c in fails:
        side.text(0, y, "✗ " + c["rule"][:60], fontsize=6, color="#B03A2E", va="top", transform=side.transAxes)
        side.text(0.03, y - 0.015, str(c["measured"])[:70], fontsize=5.4, color=DIM, va="top", transform=side.transAxes)
        y -= 0.034
    side.text(0, y, "Full list: checks.json · concept.md", fontsize=6, color=DIM, va="top", transform=side.transAxes)
    y -= 0.04
    side.text(0, y, "Gas point position along the window wall is not in the\n"
                    "files: hob + hood drawn at d 1.80 (assumption A1).\n"
                    "Door leaves are unknown: swing zones kept clear (A4).",
              fontsize=6, color="#B0651A", va="top", transform=side.transAxes, linespacing=1.5)
    fig.savefig(path_png, dpi=200)
    fig.savefig(path_svg)
    plt.close(fig)


def draw_palette(key, path):
    P = C.PALETTES[key]
    sw = P["swatches"]
    n = len(sw)
    cols = 4
    rows = math.ceil(n / cols)
    fig = plt.figure(figsize=(12, 1.2 + rows * 3.1))
    fig.patch.set_facecolor("#FBF8F3")
    fig.text(0.03, 0.97, f"Concept {key} · {P['name']} — palette", fontsize=16, weight="bold", color=INK, va="top")
    fig.text(0.03, 0.97 - 0.32 / (1.2 + rows * 3.1) * 3, "HEX is the design value. NCS / RAL / F&B are the nearest "
             "match: confirm every colour on a physical sample in the room's north light.",
             fontsize=8, color=DIM, va="top")
    H = 1.2 + rows * 3.1
    for i, (role, finish, hexc, code) in enumerate(sw):
        r, c = divmod(i, cols)
        x = 0.03 + c * 0.24
        ytop = 1 - (1.0 + r * 3.1) / H
        ax = fig.add_axes([x, ytop - 1.85 / H, 0.22, 1.85 / H])
        ax.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96, boxstyle="round,pad=0,rounding_size=0.04",
                                    fc=hexc, ec="#00000022", lw=0.6, transform=ax.transAxes))
        ax.axis("off")
        fig.text(x, ytop - 1.95 / H, role, fontsize=9.5, weight="bold", color=INK, va="top")
        fig.text(x, ytop - 2.27 / H, finish, fontsize=7.6, color=INK, va="top", wrap=True)
        fig.text(x, ytop - 2.62 / H, f"{hexc}   ·   {code}", fontsize=7.0, color=DIM, va="top")
    fig.savefig(path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)


def lights_json(E, key):
    """Light sources for the three.js views, in the kitchen frame (the page converts to glTF)."""
    L = []
    for e in E:
        if e.cat != "light" or e.name.endswith(("_cord", "_canopy")) or "_cord" in e.name:
            continue
        g = e.g
        if e.kind == "sphere":
            L.append(dict(type="point", name=e.name, pos=[g["d"], g["w"], g["z"]], color="#FFD7A8", intensity=1.0))
        elif e.kind == "cyl" and e.name.startswith("light_spot"):
            L.append(dict(type="spot", name=e.name, pos=[g["d"], g["w"], g["z0"]], color="#FFE2BD", intensity=1.0))
        elif e.kind == "cyl" and "lens" in e.name:
            L.append(dict(type="point", name=e.name, pos=[g["d"], g["w"], g["z0"] - 0.05], color="#FFD7A8", intensity=0.8))
        elif e.kind == "box":
            d0, w0, d1, w1, z0, z1 = kcheck.bounds(e)
            up = "cove" in e.name
            L.append(dict(type="rect", name=e.name, center=[(d0 + d1) / 2, (w0 + w1) / 2, z1 + 0.005 if up else z0 - 0.005],
                          size=[d1 - d0, w1 - w0], facing="up" if up else "down", color="#FFD9A8", intensity=1.0))
    return L


def build(key):
    E = C.CONCEPTS[key]()
    out = OUT / SLUG[key]
    out.mkdir(parents=True, exist_ok=True)
    kgeom.export_glb(E, mats_for(key), str(out / f"{SLUG[key]}.glb"))
    group = ("island_", "table_spine") if key == "C" else ("island_",)
    checks, data = kcheck.quick_checks(key, E, island_group=group)
    draw_plan(key, E, data, checks, out / "plan.png", out / "plan.svg")
    draw_palette(key, out / "palette.png")
    (out / "lights.json").write_text(json.dumps(dict(shell=C.PALETTES[key]["shell"], lights=lights_json(E, key)), indent=1), encoding="utf-8")
    los_summary = {k: dict(pairs_through_door=v["pairs_through_door"], visible=v["visible"]) for k, v in data["los"].items()}
    (out / "checks.json").write_text(json.dumps(dict(
        concept=key, name=C.PALETTES[key]["name"], checks=checks,
        aisles={k: round(v, 3) for k, v in data["cl"].items()},
        triangle={k: round(v, 3) for k, v in data["legs"].items()}, triangle_total=round(data["total"], 3),
        storage_m3=round(data["storage"], 2), overhang=round(data["overhang"], 3),
        hob_landing=[round(x, 2) for x in data["hob_landing"]], sink_landing=[round(x, 2) for x in data["sink_landing"]],
        los=los_summary, elements=len(E)), indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"== {key} {C.PALETTES[key]['name']}: {len(E)} elements, storage ≈ {data['storage']:.2f} m3")
    for c in checks:
        print(f"  {c['status']:4}  {c['rule']}: {c['measured']}  {c['note']}")
    return checks, data


if __name__ == "__main__":
    keys = sys.argv[1:] or ["A", "B", "C"]
    for k in keys:
        build(k)
