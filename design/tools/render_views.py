"""
Render three.js views of a design (shell + design GLB) through headless Edge.
Cameras and lights are given in the kitchen frame (d, w, z) and converted to glTF here.

  py render_views.py concepts [A B C]      -> design/01-concepts/<slug>/view-3d.png and view-cutaway.png

Needs node + three + puppeteer-core (set KD_NODE_MODULES to the folder holding them).
"""
from __future__ import annotations
import json
import os
import subprocess
import sys
from pathlib import Path

import ksite

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
ROOT = DESIGN.parent
NODE_MODULES = os.environ.get(
    "KD_NODE_MODULES",
    r"C:\Users\Almoayad\AppData\Local\Temp\claude\99148556d5633ccb\1ee3261a-bb1c-44bd-a5fe-66de383a15d7\scratchpad\render\node_modules")


def g(p):
    """kitchen frame (d, w, z) -> glTF (x, y, z)"""
    return list(ksite.to_gltf(*p)) if hasattr(ksite, "to_gltf") else [ksite.HALL_FACE_X - p[0], p[2], ksite.WINDOW_FACE_Z - p[1]]


def site_url(path: Path):
    return "/site/" + path.resolve().relative_to(ROOT).as_posix()


def windows():
    out = []
    for win in (ksite.WINDOW_BIG, ksite.WINDOW_SLOT):
        dc = (win["d0"] + win["d1"]) / 2
        zc = (win["sill"] + win["head"]) / 2
        out.append(dict(center=g((dc, -0.10, zc)), look=g((dc, 3.0, zc)),
                        width=win["d1"] - win["d0"], height=win["head"] - win["sill"]))
    return out


def lights(lights_file: Path):
    L = json.loads(lights_file.read_text(encoding="utf-8"))
    out = []
    for l in L["lights"]:
        l = dict(l)
        p = l.pop("pos", None) or l.pop("center")
        l["pos"] = g(p)
        out.append(l)
    return L["shell"], out


VIEWS = {
    # name: camera (pos, target in d,w,z), vertical fov, mode
    "hero": dict(pos=(1.32, 5.30, 1.60), target=(5.1, 0.95, 1.00), fov=56, mode="interior"),
    "cutaway": dict(pos=(3.60, 8.4, 10.8), target=(3.60, 2.25, 0.0), fov=34, mode="cutaway"),
}


def job_for(glb: Path, lights_file: Path, view: str, out: Path, **over):
    shell, L = lights(lights_file)
    v = VIEWS[view]
    job = dict(
        width=1800, height=1125, shell_glb=site_url(ROOT / "base-shell.glb"), glbs=[site_url(glb)],
        shell=shell, lights=L, windows=windows(), mode=v["mode"], cut=2.45,
        camera=dict(pos=g(v["pos"]), target=g(v["target"]), fov=v["fov"]),
        ceiling=dict(x0=-8.5, x1=8.5, z0=-7.0, z1=8.0, y=ksite.CEILING),
        key=dict(color="#eef2f5", intensity=1.4, pos=g((3.46, -5.5, 6.5)), target=g((3.46, 2.5, 0.0))),
        exposure=0.86, env=0.45, hemi=0.25, window_nits=3.0, pendant_cd=3.5, spot_cd=6.0, strip_nits=7.0,
        emissive=1.6, ao=0.9, ao_radius=0.35, out=str(out),
    )
    if v["mode"] == "cutaway":
        job.update(env=0.55, hemi=0.45, hide_nodes=["stair", "ctx"], key=dict(color="#f4f1ea", intensity=2.2, pos=g((1.0, -4.0, 9.0)), target=g((4.0, 3.0, 0.0))))
    job.update(over)
    return job


def run(jobs):
    spec = TOOLS / "render" / "_job.json"
    spec.write_text(json.dumps(dict(project_root=str(ROOT), jobs=jobs), indent=1), encoding="utf-8")
    env = dict(os.environ, KD_NODE_MODULES=NODE_MODULES)
    subprocess.run(["node", str(TOOLS / "render" / "render.cjs"), str(spec)], check=True, env=env)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "concepts"
    if what == "concepts":
        slugs = {"A": "A-quiet-stone", "B": "B-clay-house", "C": "C-evening-walnut"}
        keys = sys.argv[2:] or list(slugs)
        jobs = []
        for k in keys:
            d = DESIGN / "01-concepts" / slugs[k]
            jobs.append(job_for(d / f"{slugs[k]}.glb", d / "lights.json", "hero", d / "view-3d.png"))
            jobs.append(job_for(d / f"{slugs[k]}.glb", d / "lights.json", "cutaway", d / "view-cutaway.png"))
        run(jobs)
