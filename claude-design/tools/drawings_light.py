"""
Lighting plan drawing and materials board for the North Lantern kitchen.

  py -3.14 drawings.py light     -> drawings/lighting-plan.png + lighting-plan.pdf (claude-design/)
  py -3.14 drawings.py board     -> materials-board.png (claude-design/)

Fitting positions are read from kitchen-design.glb (every node named light_*); the schedule rows come from
tools/_build/design.json (LIGHTS in build_design.py), so the drawing, lighting-plan.md and the model cannot disagree.
"""
from __future__ import annotations
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image
from shapely.geometry import box as sbox
from shapely.ops import unary_union
from matplotlib.patches import Rectangle, Circle, Polygon as MPoly

import kdraw
from kdraw import C, SERIF, MONO, plt
import ksite
import check_rules as cr
from drawings import objects, DESIGN, OUTD, D, CHK, A3, MM, MATC, scaled_axes, shell_plan, save, fp_patch

TOOLS = Path(__file__).resolve().parent

CIRCUIT_COL = {
    "L1": "#B4553A", "L2": "#C8892C", "L3": "#D9A441", "L4": "#3F6F80", "L5": "#2B5463",
    "L6": "#A07A4E", "L7": "#7C5A8A", "L8": "#6B7B52", "L9": "#5E4331", "L10": "#C4683F",
}
# node-name prefix -> circuit (longest prefix wins); ten circuits since the lantern screen and the end-wall art came out (2026-11-20)
PREFIX = {
    "light_down_": "L1", "light_pendant_": "L2", "light_line_B4": "L3",
    "light_under_wallcab": "L4", "light_hood_task": "L5", "light_up_": "L6", "light_wallcab_": "L7",
    "light_toe_": "L8", "light_island_slab": "L8", "light_painting": "L9", "light_shelf_hood_": "L10",
}
SKIP_END = ("_lens", "_cord", "_rose", "_cap", "_bulb", "_diffuser")


def circuit(name):
    if name.endswith(SKIP_END) or "_rod_" in name:
        return None
    for p in sorted(PREFIX, key=len, reverse=True):
        if name.startswith(p):
            return PREFIX[p]
    return None


def scene_levels(txt):
    out = {}
    for part in txt.split("·"):
        bits = part.strip().split(" ", 1)
        if len(bits) == 2:
            out[bits[0]] = bits[1]
    return out


# ------------------------------------------------------------------------------------------------
def lighting():
    O = objects()
    fig = plt.figure(figsize=A3)
    kdraw.title_block(fig, "Lighting plan", "North Lantern · ten circuits, every one dimmable · warm 2400-3000 K, CRI 90-97 · "
                      "positions read from kitchen-design.glb", "SHEET 04 · LIGHTING · 1:40 @ A3",
                      note="Ceiling 3.20. Nothing is fixed to beam B4 (the light line hangs from the slab on rods). "
                           "Drivers in the 2.35 voids and the bench plinth; keypad positions to confirm with the electrician.")
    xlim, ylim = (-0.55, 7.75), (-0.55, 6.05)
    ax = scaled_axes(fig, 16, 64, xlim, ylim, 40, invert_y=True)
    ax.add_patch(MPoly(np.asarray(cr.OUTLINE.exterior.coords), closed=True, fc="#F4EEE5", ec="none", zorder=1))
    shell_plan(ax)

    # furniture context (light), wall units dashed
    ctx_cats = ("base", "tall", "worktop", "island", "appliance", "bench", "furniture")
    for o in O.values():
        if o.cat in ctx_cats and not cr.is_part(o.name) and o.z0 < 1.2 and not o.name.startswith(("bench_pillow", "bench_cushion")):
            fp_patch(ax, o.fp, "#E6DDCF", ec="#C9BCA9", lw=0.3, z=5)
    for o in O.values():
        if o.cat == "wallcab" and o.name.count("_") == 3:
            fp_patch(ax, o.fp, "none", ec="#B5A792", lw=0.4, z=6, ls=(0, (3, 2)))
    fp_patch(ax, O["hood_mantel"].fp, "none", ec="#B5A792", lw=0.5, z=6, ls=(0, (3, 2)))

    # fittings
    groups = {}
    for o in O.values():
        c = circuit(o.name)
        if c is None:
            continue
        groups.setdefault(c, []).append(o)
    for c, objs in groups.items():
        col = CIRCUIT_COL[c]
        for o in objs:
            if c == "L1":
                cx, cy = (o.d0 + o.d1) / 2, (o.w0 + o.w1) / 2
                ax.add_patch(Circle((cx, cy), 0.075, fc="white", ec=col, lw=1.1, zorder=30))
                ax.plot([cx - 0.05, cx + 0.05], [cy, cy], color=col, lw=0.6, zorder=31)
                ax.plot([cx, cx], [cy - 0.05, cy + 0.05], color=col, lw=0.6, zorder=31)
            elif c == "L2":
                cx, cy = (o.d0 + o.d1) / 2, (o.w0 + o.w1) / 2
                ax.add_patch(Circle((cx, cy), 0.11, fc=col, ec=col, lw=0.6, alpha=0.35, zorder=30))
                ax.add_patch(Circle((cx, cy), 0.11, fc="none", ec=col, lw=0.9, zorder=31))
            elif o.fp.area > 0.3:
                fp_patch(ax, o.fp.buffer(-0.03), "none", ec=col, lw=1.4, z=29, ls=(0, (4, 2)))
            else:
                g = o.fp if o.fp.area > 0.004 else o.fp.buffer(0.025)
                if (o.d1 - o.d0) < 0.03 or (o.w1 - o.w0) < 0.03:
                    g = o.fp.buffer(0.022)
                fp_patch(ax, g, col, ec=col, lw=0.3, z=28 if c in ("L8", "L6") else 29, alpha=0.55 if c in ("L8", "L6") else 0.9)

    # labels: one tag per fitting group (downlights each get a small number)
    tag = lambda x, y, t, col, fs=5.6: ax.text(x, y, t, fontsize=fs, family=MONO, color="white", ha="center", va="center", zorder=50,
                                               bbox=dict(fc=col, ec="none", pad=0.35, boxstyle="round,pad=0.25"))
    for i, (d, w) in enumerate(D["downlights"], 1):
        ax.text(d + 0.10, w - 0.10, f"L1.{i}", fontsize=4.6, family=MONO, color=CIRCUIT_COL["L1"], zorder=50)
    spots = {
        "L2": (D["pendants_d"][0] - 0.30, 2.42), "L3": (5.42, 3.70),
        "L5": (1.80, 0.75), "L7": (5.43, 0.58), "L9": (2.70, 5.30), "L10": (2.52, 0.40),
    }
    for c, (x, y) in spots.items():
        tag(x, y, c, CIRCUIT_COL[c])
    for x, y in ((6.30, 0.42), (0.80, 0.42), (0.44, 1.20), (6.82, 1.97)):          # strips under the four wall-cupboard runs
        tag(x, y, "L4", CIRCUIT_COL["L4"], fs=5.0)
    for x, y in ((7.12, 0.20), (0.30, 3.30), (4.60, 0.17), (0.17, 0.80)):          # uplights: corner unit, heater, wall cupboards
        tag(x, y, "L6", CIRCUIT_COL["L6"], fs=5.0)
    for x, y in ((3.46, 3.20), (2.70, 4.88), (4.0, 0.70)):
        tag(x, y, "L8", CIRCUIT_COL["L8"], fs=5.0)
    ax.text(3.46, 1.55, "pendants 0.75 over the slab, on the window axis", fontsize=5.0, family=MONO, color=C["muted"], ha="center",
            zorder=50)
    ax.text(5.20, 4.02, "light line beside B4\n3 rods to the slab", fontsize=5.0, family=MONO, color=CIRCUIT_COL["L3"], ha="left",
            va="bottom", zorder=50)
    kdraw.north_arrow(ax, 7.45, 5.70, 0.35)
    ax.text(2.8, 5.95, "SITTING ROOM", fontsize=7, family=SERIF, color=C["muted"], ha="center", zorder=48)
    ax.text(-0.42, 3.0, "BIG HALL", fontsize=7, family=SERIF, color=C["muted"], ha="center", rotation=90, zorder=48)

    # ---- right column: schedule ----
    x0 = 0.585
    fw, fh = A3
    y = 0.86
    fig.text(x0, y, "Schedule", family=SERIF, fontsize=13, va="top")
    y -= 0.035
    cols = [(0.0, "ID"), (0.035, "FITTING"), (0.215, "QTY"), (0.245, "K / CRI"), (0.300, "OUTPUT"), (0.360, "MOUNT")]
    for dx, t in cols:
        fig.text(x0 + dx, y, t, fontsize=5.6, family=MONO, color=C["muted"], va="top")
    y -= 0.016
    for L in D["lights"]:
        col = CIRCUIT_COL.get(L["id"], C["ink"])
        fig.patches.append(Rectangle((x0, y - 0.011), 0.026, 0.012, transform=fig.transFigure, fc=col, ec="none"))
        fig.text(x0 + 0.013, y - 0.005, L["id"], fontsize=5.6, family=MONO, color="white", ha="center", va="center")
        name = textwrap.wrap(L["name"], 34)
        mount = textwrap.wrap(str(L["h"]), 21)
        fig.text(x0 + 0.035, y, "\n".join(name), fontsize=6.0, va="top", linespacing=1.25)
        fig.text(x0 + 0.215, y, str(L["qty"]), fontsize=6.0, family=MONO, va="top")
        fig.text(x0 + 0.245, y, f"{L['cct'].replace(' K', '')} / {L['cri']}", fontsize=6.0, family=MONO, va="top")
        fig.text(x0 + 0.300, y, textwrap.fill(L["lm"], 12), fontsize=5.6, family=MONO, va="top", linespacing=1.2)
        fig.text(x0 + 0.360, y, "\n".join(mount[:4]), fontsize=5.2, va="top", linespacing=1.2, color=C["muted"])
        y -= 0.0115 * max(len(name), min(len(mount), 4), 1 + L["lm"].count(" ") // 2) + 0.007

    # ---- scenes ----
    y -= 0.012
    fig.text(x0, y, "Scenes · dim level %", family=SERIF, fontsize=13, va="top")
    y -= 0.033
    sc_cols = [(0.0, "ID"), (0.06, "COOKING"), (0.14, "DAYTIME"), (0.22, "EVENING")]
    for dx, t in sc_cols:
        fig.text(x0 + dx, y, t, fontsize=5.6, family=MONO, color=C["muted"], va="top")
    y -= 0.015
    for L in D["lights"]:
        lv = scene_levels(L["scenes"])
        fig.text(x0, y, L["id"], fontsize=6.0, family=MONO, color=CIRCUIT_COL.get(L["id"], C["ink"]), va="top")
        for (dx, _), key in zip(sc_cols[1:], ("Cooking", "Daytime", "Evening")):
            fig.text(x0 + dx, y, lv.get(key, "-"), fontsize=6.0, family=MONO, va="top")
        y -= 0.0125
    y -= 0.010
    notes = ["Cooking: every task light up, the room bright and even.",
             "Daytime: north light does the work; the glass display cabinet glows softly.",
             "Evening: the glow over the 2.35 tops, the strips under the wall cupboards and the picture light carry the room; "
             "downlights almost off.",
             "One scene keypad at door H and one at door 4 (positions to confirm); a night path on the toe lights at 10 %."]
    for n in notes:
        for ln in textwrap.wrap(n, 88):
            fig.text(x0, y, ln, fontsize=6.2, va="top")
            y -= 0.0125
        y -= 0.003
    fig.text(x0, 0.05, f"checker: {CHK['passed']} PASS · {CHK['failed']} FAIL · {CHK['notes']} NOTE  (tools/check_rules.py)",
             fontsize=6.4, family=MONO, color=C["ink"])
    OUTD.mkdir(exist_ok=True)
    fig.savefig(OUTD / "lighting-plan.png", dpi=170)
    fig.savefig(DESIGN / "lighting-plan.pdf")
    plt.close(fig)
    print("wrote", OUTD / "lighting-plan.png", "and", DESIGN / "lighting-plan.pdf")


# ------------------------------------------------------------------------------------------------
# materials board
def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def _noise(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // scale), max(2, w // scale)))
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, float) / 255


def swatch(kind, hexc, h=330, w=480, seed=1, hex2=None):
    base = np.ones((h, w, 3)) * _rgb(hexc)
    yy, xx = np.mgrid[0:h, 0:w] / max(h, w)
    n = _noise(h, w, 24, seed) - 0.5
    fine = _noise(h, w, 3, seed + 7) - 0.5
    if kind == "matt":
        out = base * (1 + 0.035 * n[..., None] + 0.02 * fine[..., None])
    elif kind == "flute":
        fl = 0.5 + 0.5 * np.cos(2 * np.pi * xx * w / 26)
        out = base * (0.90 + 0.12 * fl[..., None] + 0.02 * fine[..., None])
    elif kind == "gloss":
        g = np.exp(-((xx - 0.32) ** 2 / 0.02 + (yy - 0.25) ** 2 / 0.08))
        out = base * (0.97 + 0.03 * n[..., None]) + 0.22 * g[..., None]
    elif kind == "plaster":
        out = base * (1 + 0.07 * n[..., None] + 0.04 * fine[..., None])
    elif kind == "brushed":
        streak = _noise(h, w, 2, seed)
        streak = np.asarray(Image.fromarray((streak * 255).astype(np.uint8)).resize((w // 40, h)).resize((w, h), Image.BICUBIC), float) / 255
        sheen = 0.5 + 0.5 * np.cos(2 * np.pi * (xx * 0.8 + 0.1))
        out = base * (0.80 + 0.22 * sheen[..., None] + 0.10 * (streak[..., None] - 0.5))
    elif kind == "reeded":
        r = 0.5 + 0.5 * np.cos(2 * np.pi * xx * w / 14)
        glow = 1 - 0.5 * np.abs(yy - 0.45)
        out = base * (0.86 + 0.16 * r[..., None]) * glow[..., None] + 0.06
    elif kind == "ribbed":
        r = 0.5 + 0.5 * np.cos(2 * np.pi * xx * w / 32)
        out = base * (0.80 + 0.25 * r[..., None]) + 0.05 * np.exp(-((xx - 0.5) ** 2) / 0.05)[..., None]
    elif kind == "leather":
        out = base * (1 + 0.10 * n[..., None] + 0.08 * fine[..., None] - 0.12 * yy[..., None])
    elif kind == "walnut":
        # quarter-sawn look: straight streaks along the board, a gentle drift, no waves
        rng = np.random.default_rng(seed + 7)
        rows = np.convolve(rng.normal(size=h), np.ones(3) / 3, "same")
        warp = _noise(h, w, 120, seed) * 2.5
        grain = np.sin(yy * h / 5.5 + warp)
        rays = _noise(h, w, 4, seed + 3)
        streak = np.clip(rows, -2, 2)[:, None] / 2 * np.ones((1, w))
        out = base * (0.88 + 0.04 * grain[..., None] + 0.10 * streak[..., None] + 0.02 * (rays[..., None] - 0.5))
    elif kind == "velvet":
        sheen = 0.5 + 0.5 * np.cos(2.4 * (xx - 0.15) + 1.6 * (yy - 0.3))
        out = base * (0.84 + 0.20 * sheen[..., None] + 0.03 * fine[..., None])
        if hex2:
            b2 = np.ones((h, w, 3)) * _rgb(hex2) * (0.84 + 0.20 * sheen[..., None] + 0.03 * fine[..., None])
            out = np.where((xx * max(h, w) / w > 0.5)[..., None], b2, out)
    elif kind == "metal":
        g = 0.5 + 0.5 * np.cos(2 * np.pi * (xx * 0.7 - yy * 0.3))
        out = base * (0.82 + 0.25 * g[..., None])
    else:
        out = base
    return np.clip(out, 0, 1)


def tex_crop(path, h=330, w=480, box=None):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(box)
    im = im.resize((w, int(im.height * w / im.width))) if im.width / im.height < w / h else im.resize((int(im.width * h / im.height), h))
    l, t = (im.width - w) // 2, (im.height - h) // 2
    return np.asarray(im.crop((l, t, l + w, t + h)), float) / 255


BOARD = [
    ("tex", "calacatta_warm.jpg", "#EAE2D5", "Worktop + island slab", "warm Calacatta-look stone, gold-beige veins; 20 mm worktops, 60 mm honed island slab, R200 corners"),
    ("tex", "tile1_h.jpg", "#F1ECE4", "Tile 1 · walls", "white marble-look porcelain 60 × 120 (ASSUMED), warm gold veins, polished; book-matched on the gas axis"),
    ("tex", "tile2_floor.jpg", "#D8C8B0", "Tile 2 · floor", "LYRA BEIGE travertine-look porcelain 60 × 120 matt (Sohar), stack bond, joint on the window axis"),
    ("flute", None, "#8A715C", "Taupe matt", "bases, the corner and heater tall units, bench body; fluted on the island body; super-matt anti-fingerprint"),
    ("gloss", None, "#E6D7C1", "Cream gloss", "the wall cupboards on all three walls; high-gloss lacquer that catches the north sky"),
    ("plaster", None, "#E9DCC8", "Cream plaster", "the hood mantel: lime plaster, hand-trowelled, sealed"),
    ("plaster", None, "#EFE8DD", "Limewash walls", "warm white mineral paint on every wall above the splash"),
    ("brushed", None, "#9C7A4F", "Brushed bronze", "pulls, trims, the floor inlay, light profiles, sink; PVD or real bronze, satin"),
    ("metal", None, "#4A3B2E", "Dark bronze", "picture frames, shelf brackets, the vent slot"),
    ("gloss", None, "#E4ECEA", "Clear glass", "the display cupboard's door and shelves over the window-wall run, lit from inside; 6 mm toughened"),
    ("ribbed", None, "#F0DDBF", "Ribbed amber glass", "the three island pendants, 2400 K"),
    ("leather", None, "#7A5C44", "Cognac leather", "the five stools: saddle leather on a bronze frame"),
    ("walnut", None, "#5E4331", "Oiled walnut", "the 1W bench top, 30 mm, proud edge; hard-wax oil"),
    ("velvet", None, "#D9CBB4", "Velvet · seat", "the bench's 80 mm seat cushion: performance velvet, oat"),
    ("velvet", None, "#BFA587", "Velvet · cushions", "loose cushions in sand and cream, 360-400 square", "#E6DCCB"),
    ("metal", None, "#D7C9B2", "Champagne appliances", "fridge doors, coffee machine; soft metallic, no chrome"),
]


def board():
    fig = plt.figure(figsize=A3)
    kdraw.title_block(fig, "Materials", "North Lantern · fewer, quieter materials: two cabinet colours, one stone, two tiles, one metal, "
                      "and the owner's bench in walnut and velvet", "MATERIALS BOARD",
                      note="Swatches are drawn, not photographed: colours match the model's materials (hex codes). "
                           "Confirm every finish with a physical sample under the kitchen's own north light.")
    fw, fh = A3
    cols, rows = 4, 4
    sw_w, sw_h = 56, 38            # mm
    gx, gy = 7, 17
    x_start, y_top = 16, 236
    for i, row in enumerate(BOARD):
        kind, tex, hexc, title, desc = row[:5]
        hex2 = row[5] if len(row) > 5 else None
        r, c = divmod(i, cols)
        x = x_start + c * (sw_w + gx)
        y = y_top - r * (sw_h + gy) - sw_h
        axs = fig.add_axes([x * MM / fw, y * MM / fh, sw_w * MM / fw, sw_h * MM / fh])
        arr = tex_crop(TOOLS / "_build" / "tex" / tex, box=None) if kind == "tex" else swatch(kind, hexc, seed=i + 3, hex2=hex2)
        axs.imshow(arr, aspect="auto", interpolation="bilinear")
        axs.set_xticks([]); axs.set_yticks([])
        for sp in axs.spines.values():
            sp.set_color("#B9AD9D"); sp.set_linewidth(0.4)
        fig.text(x * MM / fw, (y - 3.2) * MM / fh, title, family=SERIF, fontsize=8.6, va="top")
        fig.text((x + sw_w) * MM / fw, (y - 3.2) * MM / fh, hexc + (f" / {hex2}" if hex2 else ""), family=MONO, fontsize=5.0,
                 color=C["muted"], ha="right", va="top")
        fig.text(x * MM / fw, (y - 7.6) * MM / fh, textwrap.fill(desc, 54), fontsize=5.4, va="top", color=C["ink"], linespacing=1.25)
    # right column: the palette in the room
    xr = x_start + cols * (sw_w + gx) + 4
    fig.text(xr * MM / fw, 240 * MM / fh, "In the room", family=SERIF, fontsize=13, va="bottom")
    shots = [("03-island.png", "evening: stone, taupe, bronze, amber glass"), ("11-bench.png", "the owner's bench at 1W: walnut + velvet"),
             ("04-window-wall.png", "daytime: Tile 1, cream plaster, cream gloss")]
    yy = 236
    for fn, cap in shots:
        p = DESIGN / "renders-photo" / fn.replace(".png", ".jpg")   # the photo-real version (photo_finish.py) if there is one
        if not p.exists():
            p = DESIGN / "renders" / fn
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB")
        wmm = 420 - 16 - xr
        hmm = wmm * im.height / im.width
        hmax = (236 - 24 - 9 * len(shots)) / len(shots)      # all three must fit above the footer
        if hmm > hmax:
            hmm, wmm = hmax, hmax * im.width / im.height
        yy -= hmm
        axs = fig.add_axes([xr * MM / fw, yy * MM / fh, wmm * MM / fw, hmm * MM / fh])
        axs.imshow(np.asarray(im.resize((900, int(900 * im.height / im.width)))))
        axs.set_xticks([]); axs.set_yticks([])
        for sp in axs.spines.values():
            sp.set_visible(False)
        fig.text(xr * MM / fw, (yy - 2.5) * MM / fh, cap, fontsize=5.6, color=C["muted"], va="top")
        yy -= 9
    fig.savefig(DESIGN / "materials-board.png", dpi=180)
    plt.close(fig)
    print("wrote", DESIGN / "materials-board.png")
