"""Finish the photo-real versions of the renders: renders-photo/_raw/<view>.jpg|.webp -> renders-photo/<view>.jpg.

The photo-real versions were made by an AI image model (Google Gemini image generation; FLUX.1 Kontext for the first
tests) from the Cycles renders, with a prompt that asks it to keep the camera, the shapes and the colours. The model
keeps the layout well but lets the colours drift a little (the taupe turns greyer, the cream cooler). This script pulls
the colours back to the render: the photo's low-frequency colour (Lab a/b) is replaced by the render's, and part of its
low-frequency lightness, so the fine photographic texture stays and the palette is the design's own.

  py -3.14 photo_finish.py              # every view that has a raw photo
  py -3.14 photo_finish.py 09-cooking   # one view
"""
from __future__ import annotations
import sys
from pathlib import Path

import cv2
import numpy as np

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
R = DESIGN / "renders"
OUT = DESIGN / "renders-photo"
RAW = OUT / "_raw"
VIEWS = ["01-door4", "02-door-h", "03-island", "04-window-wall", "05-far-end", "06-cutaway", "07-evening",
         "08-detail", "08b-detail", "09-cooking", "10-oblique", "11-bench", "12-sink-wall", "13-corner"]
CHROMA = 1.0     # share of the render's low-frequency colour taken back
LIGHT = 0.4      # share of the render's low-frequency lightness taken back
SIGMA = 0.02     # blur radius, as a share of the image width


def read(p: Path) -> np.ndarray:
    return cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)


def raw_for(view: str) -> Path | None:
    for ext in ("jpg", "png", "webp"):   # Gemini results (.jpg) win over the first FLUX tests (.webp)
        p = RAW / f"{view}.{ext}"
        if p.exists():
            return p
    return None


def finish(view: str) -> Path | None:
    src = raw_for(view)
    if src is None:
        return None
    photo = read(src)
    render = cv2.resize(read(R / f"{view}.png"), (photo.shape[1], photo.shape[0]), interpolation=cv2.INTER_AREA)
    lab_p = cv2.cvtColor(photo.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)
    lab_r = cv2.cvtColor(render.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)
    s = photo.shape[1] * SIGMA
    d = cv2.GaussianBlur(lab_r, (0, 0), s) - cv2.GaussianBlur(lab_p, (0, 0), s)
    out = lab_p.copy()
    out[..., 1:] += CHROMA * d[..., 1:]
    out[..., 0] = np.clip(out[..., 0] + LIGHT * d[..., 0], 0, 100)
    bgr = np.clip(cv2.cvtColor(out, cv2.COLOR_Lab2BGR) * 255, 0, 255).astype(np.uint8)
    dst = OUT / f"{view}.jpg"
    ok, buf = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 92])
    buf.tofile(str(dst))
    return dst


if __name__ == "__main__":
    views = sys.argv[1:] or VIEWS
    for v in views:
        r = finish(v)
        print(f"{v}: {'-> ' + r.name if r else 'no raw photo yet'}")
