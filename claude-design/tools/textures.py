"""
Procedural textures for the two owner tiles (no photos of the real tile faces are in the files,
so these are look-alikes for the renders only: colour sampled from the owner's photos).

  tile1_marble_h.jpg  Tile 1, white marble-look, gold veins, polished. 60x120 laid horizontally.
                      Texture covers 2.40 (u) x 1.20 (v) m = 2 x 2 tiles, joints baked in.
  tile1_marble_v.jpg  Tile 1 laid vertically (hood wall, book-matched by mirroring in the UVs).
                      Texture covers 1.20 (u) x 2.40 (v) m = 2 x 2 tiles.
  tile2_lyra.jpg      Tile 2, LYRA BEIGE travertine-look, matt, 60x120, long side along u.
                      Texture covers 2.40 (u) x 1.20 (v) m = 2 x 2 tiles.
The texture edges sit on grout joints, so the repeat seam hides in a joint.
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent / "_build" / "tex"
PX_PER_M = 853            # 2048 px / 2.40 m


def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def noise(h, w, cells_y, cells_x, rng):
    """Smooth value noise in [0, 1] (bicubic upsampling of a random grid)."""
    g = rng.random((max(2, cells_y), max(2, cells_x)))
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, float) / 255


def fbm(h, w, base_y, base_x, octaves, rng, gain=0.5):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += amp * noise(h, w, base_y * 2 ** o, base_x * 2 ** o, rng)
        tot += amp
        amp *= gain
    return out / tot


def joints(img, tiles_u, tiles_v, color, px=2):
    h, w, _ = img.shape
    c = _hex(color)
    for k in range(tiles_u):
        x = int(round(k * w / tiles_u))
        img[:, max(0, x - px // 2): x + (px - px // 2)] = c
    for k in range(tiles_v):
        y = int(round(k * h / tiles_v))
        img[max(0, y - px // 2): y + (px - px // 2), :] = c
    img[:, -1:] = c
    img[-1:, :] = c
    return img


def marble(w, h, seed, angle_deg, bold=1.0):
    rng = np.random.default_rng(seed)
    Y, X = np.mgrid[0:h, 0:w] / PX_PER_M          # metres
    base = _hex("#F1EEE8")
    cloud = fbm(h, w, 3, 3 * w // h, 5, rng)
    img = base[None, None, :] * (1 - 0.035 * (cloud[..., None] - 0.5))
    a = np.radians(angle_deg)
    warp = fbm(h, w, 2, 2 * w // h, 3, rng)
    wig = fbm(h, w, 10, 10 * w // h, 4, rng)
    t = (X * np.cos(a) + Y * np.sin(a)) * 0.95 + 0.9 * warp + 0.10 * wig
    v = 1 - np.abs(np.sin(np.pi * t))
    gold = _hex("#B48F57")
    grey = _hex("#B9B1A6")
    amp = 0.45 + 0.55 * fbm(h, w, 3, 3 * w // h, 3, rng)       # veins fade in and out along their length
    main = np.clip((v ** (45 / bold) + 0.30 * v ** (10 / bold)) * amp, 0, 1)
    warp2 = fbm(h, w, 6, 6 * w // h, 4, rng)
    t2 = (X * np.cos(a + 0.5) + Y * np.sin(a + 0.5)) * 2.2 + 0.8 * warp2
    v2 = 1 - np.abs(np.sin(np.pi * t2))
    fine = np.clip(v2 ** 140, 0, 1) * 0.55
    img = img * (1 - main[..., None] * 0.85) + gold * main[..., None] * 0.85
    img = img * (1 - fine[..., None]) + grey * fine[..., None]
    return np.clip(img, 0, 1)


def travertine(w, h, seed):
    rng = np.random.default_rng(seed)
    base = _hex("#D9C8AC")
    streak = fbm(h, w, 70, 4, 4, rng)                 # stretched along u (long side of the tile)
    cloud = fbm(h, w, 3, 6, 5, rng)
    img = base[None, None, :] * (1 + 0.04 * (streak[..., None] - 0.5) + 0.05 * (cloud[..., None] - 0.5))
    # fine darker veins running along u
    Y, X = np.mgrid[0:h, 0:w] / PX_PER_M
    warp = fbm(h, w, 6, 2, 3, rng)
    t = Y * 9.0 + 0.6 * warp
    v = 1 - np.abs(np.sin(np.pi * t))
    lines = np.clip(v ** 90, 0, 1) * 0.10
    img = img * (1 - lines[..., None])
    # small filled pores, elongated along u
    n = int(w * h / 9000)
    ys, xs = rng.integers(0, h, n), rng.integers(0, w, n)
    for y, x in zip(ys, xs):
        L = int(rng.integers(3, 16))
        img[y:y + 2, x:x + L] *= 0.93
    return np.clip(img, 0, 1)


def save(arr, name, quality=88):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    Image.fromarray((arr * 255).astype(np.uint8)).save(p, quality=quality, subsampling=0)
    return p


def build():
    paths = {}
    m = marble(2048, 1024, 11, 28)
    paths["tile1_marble_h"] = save(joints(m, 2, 2, "#E2DBD0"), "tile1_marble_h.jpg")
    mv = marble(1024, 2048, 23, 68, bold=1.25)
    paths["tile1_marble_v"] = save(joints(mv, 2, 2, "#E2DBD0"), "tile1_marble_v.jpg")
    t = travertine(2048, 1024, 5)
    paths["tile2_lyra"] = save(joints(t, 2, 2, "#C4B091"), "tile2_lyra.jpg")
    return paths


if __name__ == "__main__":
    for k, p in build().items():
        print(k, p, p.stat().st_size // 1024, "KB")
