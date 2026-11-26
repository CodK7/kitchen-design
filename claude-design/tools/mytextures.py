"""
Procedural textures for the North Lantern design (look-alikes for renders and the viewer; the real
products are named in materials.md).

  calacatta_warm.jpg   worktop + island slab: warm Calacatta, honed, soft beige-gold veins.
                       Covers 3.24 (u) x 1.20 (v) m, one slab.
  tile1_h.jpg          Tile 1 (ASSUMED 60x120, white marble-look, gold veins, polished), laid horizontally.
                       Covers 2.40 x 1.20 m = 2 x 2 tiles, 2 mm warm-white joints baked in.
  tile2_floor.jpg      Tile 2 LYRA BEIGE (60x120, matt, travertine-look), long side along u.
                       Covers 2.40 x 1.20 m = 2 x 2 tiles, 2 mm sand joints baked in.
  painting_horizon.jpg the horizon painting on the south wall (1.12 x 0.56 m).
  art_end_wall.jpg     the end-wall artwork (1.00 x 0.70 m).
Every repeat edge sits on a grout joint or a slab joint.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from textures import fbm, joints, marble, travertine, _hex

OUT = Path(__file__).resolve().parent / "_build" / "tex"


def save(arr, name, quality=90):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(p, quality=quality, subsampling=0)
    return p


def calacatta(w=2048, h=758, seed=7):
    rng = np.random.default_rng(seed)
    ppm = w / 3.24
    Y, X = np.mgrid[0:h, 0:w] / ppm
    base = _hex("#EEE7DC")
    cloud = fbm(h, w, 3, 8, 5, rng)
    img = base[None, None, :] * (1 - 0.05 * (cloud[..., None] - 0.5))
    warm = fbm(h, w, 2, 5, 3, rng)
    img = img * (1 - 0.03 * warm[..., None]) + _hex("#E3D3BC") * 0.03 * warm[..., None]
    gold = _hex("#B39066")
    taupe = _hex("#9C8A78")
    # two broad drifting veins across the slab + a fine network
    for k, (ang, f, amp_s, col, wid) in enumerate([(18, 0.55, 1.0, gold, 26), (-12, 0.8, 0.8, taupe, 34),
                                                   (35, 1.6, 0.45, gold, 80)]):
        a = np.radians(ang)
        warp = fbm(h, w, 2, 4, 4, rng)
        wig = fbm(h, w, 12, 30, 3, rng)
        t = (X * np.cos(a) + Y * np.sin(a)) * f + 1.1 * warp + 0.08 * wig + k * 0.37
        v = 1 - np.abs(np.sin(np.pi * t))
        amp = (0.35 + 0.65 * fbm(h, w, 2, 6, 3, rng)) * amp_s
        m = np.clip(v ** wid * amp + 0.25 * v ** (wid / 4) * amp * 0.4, 0, 1)
        img = img * (1 - m[..., None] * 0.7) + col * m[..., None] * 0.7
    # soft honed blur
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    return np.asarray(im, float) / 255


def painting_horizon(w=1600, h=800, seed=3):
    """Abstract horizon: warm sand below, a pale apricot-grey sky, one low line of light."""
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None, :]
    sky_top, sky_low = _hex("#C9C2B8"), _hex("#EAD9C2")
    sand_hi, sand_lo = _hex("#C8AE8C"), _hex("#8E7259")
    hz = 0.60 + 0.015 * np.sin(x * 5.0) + 0.01 * (fbm(1, w, 1, 6, 3, rng) - 0.5)
    t_sky = np.clip(y / hz, 0, 1)
    sky = sky_top * (1 - t_sky[..., None]) + sky_low * t_sky[..., None]
    t_sand = np.clip((y - hz) / (1 - hz), 0, 1)
    sand = sand_hi * (1 - t_sand[..., None]) + sand_lo * t_sand[..., None]
    img = np.where((y < hz)[..., None], sky, sand)
    glow = np.exp(-((y - hz) / 0.012) ** 2) * (0.6 + 0.4 * np.exp(-((x - 0.62) / 0.25) ** 2))
    img = img + glow[..., None] * (_hex("#F7E7CD") - img) * 0.8
    # brush strokes: horizontal streak noise
    streak = fbm(h, w, 60, 3, 4, rng)
    img = img * (1 + 0.05 * (streak[..., None] - 0.5))
    # a few soft clouds
    cl = fbm(h, w, 3, 7, 4, rng)
    cl = np.clip((cl - 0.55) * 3, 0, 1) * (y < hz - 0.08)
    img = img * (1 - 0.18 * cl[..., None]) + _hex("#F3EBE0") * 0.18 * cl[..., None]
    canvas = fbm(h, w, 200, 500, 1, rng)
    img = img * (1 + 0.025 * (canvas[..., None] - 0.5))
    return np.clip(img, 0, 1)


def art_end_wall(w=1000, h=700, seed=9):
    """Quiet abstract: three soft dunes in taupe, sand and cream under a small bronze sun."""
    rng = np.random.default_rng(seed)
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    img = np.ones((h, w, 3)) * _hex("#EEE5D6")
    img *= (1 + 0.04 * (fbm(h, w, 40, 60, 3, rng)[..., None] - 0.5))
    for k, (col, y0, amp, ph, fr) in enumerate([("#D9C5A8", 0.58, 0.06, 0.3, 1.3), ("#B79C7E", 0.68, 0.07, 1.9, 1.1),
                                                ("#8A715C", 0.80, 0.05, 3.1, 1.6)]):
        edge = (y0 + amp * np.sin(X / w * np.pi * fr + ph) + 0.01 * (fbm(1, w, 1, 8, 2, rng) - 0.5)) * h
        m = Y > edge
        img[m] = img[m] * 0.15 + _hex(col) * 0.85
    sun = (X - 0.68 * w) ** 2 + (Y - 0.30 * h) ** 2 < (0.07 * w) ** 2
    img[sun] = _hex("#B08A58")
    img *= (1 + 0.03 * (fbm(h, w, 150, 200, 1, rng)[..., None] - 0.5))
    return np.clip(img, 0, 1)


def build():
    p = {}
    p["calacatta"] = save(calacatta(), "calacatta_warm.jpg")
    t1 = marble(2048, 1024, 11, 28)
    p["tile1_h"] = save(joints(t1, 2, 2, "#E6DFD4", px=3), "tile1_h.jpg")
    t2 = travertine(2048, 1024, 5)
    p["tile2_floor"] = save(joints(t2, 2, 2, "#BFAA8B", px=3), "tile2_floor.jpg")
    p["painting"] = save(painting_horizon(), "painting_horizon.jpg")
    p["art"] = save(art_end_wall(), "art_end_wall.jpg")
    return p


if __name__ == "__main__":
    for k, v in build().items():
        print(k, v, v.stat().st_size // 1024, "KB")
