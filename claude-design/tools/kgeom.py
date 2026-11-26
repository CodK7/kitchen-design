"""
Tiny geometry kit for the kitchen design: elements in the kitchen frame (d, w, z),
export to GLB in the shell's glTF frame, footprints for plans.

Frame (see ksite.py): d from the hall-side wall, w out from the window wall, z up.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
import numpy as np
import trimesh
from shapely.geometry import Polygon, Point, box as sbox
from shapely import affinity

import ksite

PLINTH = 0.10
CARCASS_TOP = 0.88
WORKTOP_TOP = 0.91
TALL_TOP = 2.35
BASE_DEPTH = 0.60       # carcass + front
WORKTOP_DEPTH = 0.62
WALLCAB = (1.50, 2.35)
WALLCAB_DEPTH = 0.35
GAP = 0.003             # shadow gap between fronts


@dataclass
class El:
    name: str
    kind: str              # box | prism | vprism_d | vprism_w | cyl | sphere
    mat: str
    cat: str               # base tall wallcab worktop splash island appliance hood screen furniture light plinth panel shelf
    g: dict = field(default_factory=dict)
    plan: bool = True
    tags: tuple = ()

    # ---- footprint & vertical extent ----
    def footprint(self):
        g = self.g
        if self.kind == "surf":
            a0, b0, a1, b1 = g["poly"].bounds
            t = 0.002
            if g["axis"] == "z":
                return g["poly"]
            if g["axis"] == "w":
                return sbox(a0, g["at"] - t, a1, g["at"] + t)
            return sbox(g["at"] - t, a0, g["at"] + t, a1)
        if self.kind == "box":
            return sbox(g["d0"], g["w0"], g["d1"], g["w1"])
        if self.kind == "prism":
            return g["poly"]
        if self.kind in ("cyl", "sphere"):
            return Point(g["d"], g["w"]).buffer(g["r"], 48)
        if self.kind == "vprism_d":     # profile in (w,z), extruded along d
            minx, miny, maxx, maxy = g["poly"].bounds
            return sbox(g["d0"], minx, g["d1"], maxx)
        if self.kind == "vprism_w":     # profile in (d,z), extruded along w
            minx, miny, maxx, maxy = g["poly"].bounds
            return sbox(minx, g["w0"], maxx, g["w1"])
        raise ValueError(self.kind)

    def zrange(self):
        g = self.g
        if self.kind == "sphere":
            return g["z"] - g["r"], g["z"] + g["r"]
        if self.kind == "surf":
            if g["axis"] == "z":
                return g["at"], g["at"]
            b = g["poly"].bounds
            return b[1], b[3]
        if self.kind in ("vprism_d", "vprism_w"):
            b = g["poly"].bounds
            return b[1], b[3]
        return g["z0"], g["z1"]

    # ---- flat textured surface (tiles): vertices (local) + uv ----
    def surf_arrays(self):
        """Triangulated flat polygon on a plane. g: axis ('w'|'d'|'z'), at, facing (+1/-1),
        poly in plane coords (a, b) = (d, z) for axis w, (w, z) for axis d, (d, w) for axis z,
        uv: dict(a0, b0, su, sv, mirror=None) -> u = (a - a0)/su (or |a - mirror|/su), v = (b - b0)/sv."""
        g = self.g
        v2, f = trimesh.creation.triangulate_polygon(g["poly"], engine="earcut")
        a, b = v2[:, 0], v2[:, 1]
        at = np.full(len(a), g["at"], float)
        if g["axis"] == "w":
            V = np.c_[a, at, b]
            n = np.array([0, 1, 0]) * g["facing"]
        elif g["axis"] == "d":
            V = np.c_[at, a, b]
            n = np.array([1, 0, 0]) * g["facing"]
        else:
            V = np.c_[a, b, at]
            n = np.array([0, 0, 1]) * g["facing"]
        # orient faces so the geometric normal = facing direction
        tri = V[f]
        cn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        flip = (cn @ n) < 0
        f = f.copy()
        f[flip] = f[flip][:, ::-1]
        uv = g["uv"]
        u = (np.abs(a - uv["mirror"]) if uv.get("mirror") is not None else (a - uv["a0"])) / uv["su"]
        v = (b - uv["b0"]) / uv["sv"]
        if uv.get("swap"):        # tile laid the other way: the texture's long side runs along b (e.g. vertical on a wall)
            u = (b - uv["b0"]) / uv["su"]
            v = (np.abs(a - uv["mirror"]) if uv.get("mirror") is not None else (a - uv["a0"])) / uv["sv"]
        return V, f, np.c_[u, v], n

    # ---- mesh in local frame ----
    def mesh_local(self) -> trimesh.Trimesh:
        g = self.g
        if self.kind == "surf":
            V, f, _, _ = self.surf_arrays()
            return trimesh.Trimesh(V, f, process=False)
        if self.kind == "box":
            ext = [g["d1"] - g["d0"], g["w1"] - g["w0"], g["z1"] - g["z0"]]
            c = [(g["d0"] + g["d1"]) / 2, (g["w0"] + g["w1"]) / 2, (g["z0"] + g["z1"]) / 2]
            return trimesh.creation.box(extents=ext, transform=trimesh.transformations.translation_matrix(c))
        if self.kind == "prism":
            m = trimesh.creation.extrude_polygon(g["poly"], g["z1"] - g["z0"])
            m.apply_translation([0, 0, g["z0"]])
            return m
        if self.kind == "cyl":
            h = g["z1"] - g["z0"]
            m = trimesh.creation.cylinder(radius=g["r"], height=h, sections=g.get("sections", 48))
            m.apply_translation([g["d"], g["w"], g["z0"] + h / 2])
            return m
        if self.kind == "sphere":
            m = trimesh.creation.icosphere(subdivisions=3, radius=g["r"])
            if "scale" in g:
                m.apply_scale(g["scale"])
            m.apply_translation([g["d"], g["w"], g["z"]])
            return m
        if self.kind == "vprism_d":
            # polygon in (a=w, b=z), extruded along t -> d
            m = trimesh.creation.extrude_polygon(g["poly"], g["d1"] - g["d0"])
            # (a,b,t) -> (d=t+d0, w=a, z=b)
            M = np.array([[0, 0, 1, g["d0"]], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
            m.apply_transform(M)
            return m
        if self.kind == "vprism_w":
            # polygon in (a=d, b=z), extruded along t -> w ; (a,b,t)->(d=a, w=t+w0, z=b)
            m = trimesh.creation.extrude_polygon(g["poly"], g["w1"] - g["w0"])
            M = np.array([[1, 0, 0, 0], [0, 0, 1, g["w0"]], [0, 1, 0, 0], [0, 0, 0, 1]], float)
            # det of [[1,0,0],[0,0,1],[0,1,0]] = -1 -> flip winding
            m.apply_transform(M)
            if np.linalg.det(M[:3, :3]) < 0 and m.volume < 0:
                m.invert()
            return m
        raise ValueError(self.kind)


# local (d,w,z) -> glTF (x,y,z): x = 1.92 - d, y = z, zg = 6.37 - w
LOCAL_TO_GLTF = np.array([
    [-1, 0, 0, ksite.HALL_FACE_X],
    [0, 0, 1, 0],
    [0, -1, 0, ksite.WINDOW_FACE_Z],
    [0, 0, 0, 1],
], float)


def to_gltf_mesh(m: trimesh.Trimesh) -> trimesh.Trimesh:
    m = m.copy()
    m.apply_transform(LOCAL_TO_GLTF)   # det = +1? [-1,0,0;0,0,1;0,-1,0] -> det = -1*(0*0-1*-1) = -1
    if m.volume < 0:
        m.invert()
    return m


def hex_to_rgba(h: str, a: float = 1.0):
    h = h.lstrip("#")
    return [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a * 255)]


def srgb_to_linear(c: float) -> float:
    """glTF colour factors are linear; the palette HEX values are sRGB."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(h: str, a: float = 1.0):
    r, g, b, _ = hex_to_rgba(h)
    return [srgb_to_linear(r / 255), srgb_to_linear(g / 255), srgb_to_linear(b / 255), a]


def export_glb(elements: list[El], materials: dict, path: str):
    from PIL import Image
    scene = trimesh.Scene()
    mats = {}
    for key, spec in materials.items():
        emissive = spec.get("emissive")
        tex = Image.open(spec["tex"]) if spec.get("tex") else None   # keeps JPEG format -> smaller GLB
        mats[key] = trimesh.visual.material.PBRMaterial(
            name=key,
            baseColorFactor=[1.0, 1.0, 1.0, 1.0] if tex is not None else hex_to_linear_rgba(spec["hex"], spec.get("alpha", 1.0)),
            baseColorTexture=tex,
            metallicFactor=spec.get("metal", 0.0),
            roughnessFactor=spec.get("rough", 0.6),
            emissiveFactor=hex_to_linear_rgba(emissive)[:3] if emissive else None,
            alphaMode="BLEND" if spec.get("alpha", 1.0) < 1 else "OPAQUE",
            doubleSided=False,
        )
    seen = set()
    for e in elements:
        if e.name in seen:
            raise ValueError(f"duplicate name {e.name}")
        seen.add(e.name)
        if e.kind == "surf":
            V, f, uv, n = e.surf_arrays()
            Vg = (LOCAL_TO_GLTF[:3, :3] @ V.T).T + LOCAL_TO_GLTF[:3, 3]
            ng = LOCAL_TO_GLTF[:3, :3] @ n
            f = f[:, ::-1]                       # the frame change has det -1: keep the face toward `facing`
            m = trimesh.Trimesh(Vg, f, vertex_normals=np.tile(ng, (len(Vg), 1)), process=False)
            m.visual = trimesh.visual.TextureVisuals(uv=uv, material=mats[e.mat])
        else:
            m = to_gltf_mesh(e.mesh_local())
            m = trimesh.graph.smooth_shade(m, angle=np.radians(25))   # split hard edges so normals stay crisp
            m.visual = trimesh.visual.TextureVisuals(material=mats[e.mat])
        scene.add_geometry(m, node_name=e.name, geom_name=e.name)
    scene.export(path, file_type="glb", include_normals=True)


def surf(name, mat, cat, axis, at, facing, poly, uv, **kw):
    """Flat textured surface (tile finish). See El.surf_arrays for the parameters."""
    kw.setdefault("plan", False)
    return El(name, "surf", mat, cat, dict(axis=axis, at=at, facing=facing, poly=poly, uv=uv), **kw)


# ------------------------------------------------------------------------------------------------
# shape helpers
# ------------------------------------------------------------------------------------------------
def rrect(d0, w0, d1, w1, r=0.0, corners="all", res=12):
    """Rounded rectangle polygon in (d, w). corners: 'all' or set of 'sw','se','nw','ne'
    where s = low w, n = high w, w(est)=low d, e(ast)=high d (just labels)."""
    if r <= 0:
        return sbox(d0, w0, d1, w1)
    if corners == "all":
        corners = {"sw", "se", "nw", "ne"}
    pts = []

    def arc(cx, cy, a0, a1):
        for i in range(res + 1):
            a = math.radians(a0 + (a1 - a0) * i / res)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    # go CCW starting bottom-left (d0,w0)
    if "sw" in corners:
        arc(d0 + r, w0 + r, 180, 270)
    else:
        pts.append((d0, w0))
    if "se" in corners:
        arc(d1 - r, w0 + r, 270, 360)
    else:
        pts.append((d1, w0))
    if "ne" in corners:
        arc(d1 - r, w1 - r, 0, 90)
    else:
        pts.append((d1, w1))
    if "nw" in corners:
        arc(d0 + r, w1 - r, 90, 180)
    else:
        pts.append((d0, w1))
    return Polygon(pts)


def stadium(d0, w0, d1, w1, res=24):
    """Pill shape, round ends along d."""
    r = (w1 - w0) / 2
    return rrect(d0, w0, d1, w1, r=r, res=res)


def arch_profile(a0, a1, b0, b_spring, res=24):
    """Arch opening polygon in (a, b): rectangle a0..a1 from b0 up to b_spring, semicircle above."""
    r = (a1 - a0) / 2
    cx = (a0 + a1) / 2
    pts = [(a0, b0), (a1, b0), (a1, b_spring)]
    for i in range(1, res):
        t = math.pi * i / res
        pts.append((cx + r * math.cos(t), b_spring + r * math.sin(t)))
    pts.append((a0, b_spring))
    return Polygon(pts)


def box(name, mat, cat, d0, d1, w0, w1, z0, z1, **kw):
    return El(name, "box", mat, cat, dict(d0=min(d0, d1), d1=max(d0, d1), w0=min(w0, w1), w1=max(w0, w1),
                                          z0=z0, z1=z1), **kw)


def prism(name, mat, cat, poly, z0, z1, **kw):
    return El(name, "prism", mat, cat, dict(poly=poly, z0=z0, z1=z1), **kw)


def cyl(name, mat, cat, d, w, r, z0, z1, **kw):
    return El(name, "cyl", mat, cat, dict(d=d, w=w, r=r, z0=z0, z1=z1), **kw)


def sphere(name, mat, cat, d, w, z, r, **kw):
    return El(name, "sphere", mat, cat, dict(d=d, w=w, z=z, r=r), **kw)


# ------------------------------------------------------------------------------------------------
# cabinet runs
# ------------------------------------------------------------------------------------------------
def _front_splits(kind):
    """Horizontal split heights of a base module front (between plinth and carcass top)."""
    if kind in ("drawers3", "hob"):
        return [0.10, 0.32, 0.60, 0.88]
    if kind in ("drawers2",):
        return [0.10, 0.49, 0.88]
    return [0.10, 0.88]


def run(prefix, wall, start, modules, front_mat, plinth_mat, carcass_mat="carcass",
        depth=BASE_DEPTH, tall_top=TALL_TOP):
    """Build a run of cabinets against a wall.

    wall: ('w', 0.0, +1)  -> wall plane w=0, run along d, fronts face +w
          ('d', 0.0, +1)  -> wall plane d=0, run along w, fronts face +d
          ('d', 7.26, -1) -> wall plane d=7.26, run along w, fronts face -d
          ('w', 4.02, -1) -> wall plane w=4.02, run along d, fronts face -w
    modules: list of (suffix, a0, a1, kind) along the run axis. kind in:
      drawers2 drawers3 hob door bin sink dw blind pullout | tall tall_fridge tall_oven tall_larder
      | open (no front) | skip (gap, nothing built)
    Returns elements (carcass+fronts+plinth), not worktops.
    """
    axis, plane, sgn = wall
    els = []

    def rect(a0, a1, t0, t1, z0, z1, name, mat, cat, **kw):
        # t measured from the wall plane into the room
        if axis == "w":
            w0, w1 = plane + sgn * t0, plane + sgn * t1
            return box(name, mat, cat, a0, a1, w0, w1, z0, z1, **kw)
        else:
            d0, d1 = plane + sgn * t0, plane + sgn * t1
            return box(name, mat, cat, d0, d1, a0, a1, z0, z1, **kw)

    for suf, a0, a1, kind in modules:
        n = f"{prefix}_{suf}"
        if kind == "skip":
            continue
        tall = kind.startswith("tall")
        top = tall_top if tall else CARCASS_TOP
        cat = "tall" if tall else "base"
        # carcass body (behind the front)
        els.append(rect(a0, a1, 0.0, depth - 0.02, PLINTH, top, n, carcass_mat, cat, tags=(kind,)))
        # plinth (recessed 5 cm)
        els.append(rect(a0, a1, 0.0, depth - 0.07, 0.0, PLINTH, n + "_plinth", plinth_mat, "plinth", plan=False))
        if kind == "open":
            continue
        # fronts
        fa0, fa1 = a0 + GAP / 2, a1 - GAP / 2
        if kind == "blind":
            continue
        if tall:
            splits = [PLINTH, top]
            if kind == "tall_oven":
                splits = [PLINTH, 0.80, 1.40, 1.85, top]
            elif kind == "tall_fridge":
                splits = [PLINTH, 1.88, top]
        else:
            splits = _front_splits(kind)
        if kind == "door2":          # two doors side by side (sink unit)
            am = (a0 + a1) / 2
            for k, (b0, b1) in enumerate(((fa0, am - GAP / 2), (am + GAP / 2, fa1))):
                els.append(rect(b0, b1, depth - 0.02, depth, PLINTH + GAP / 2, top - GAP / 2, f"{n}_front{k + 1}",
                                front_mat, "panel", plan=False))
            continue
        for i in range(len(splits) - 1):
            z0, z1 = splits[i] + GAP / 2, splits[i + 1] - GAP / 2
            mat = front_mat
            fn = f"{n}_front{i + 1}" if len(splits) > 2 else f"{n}_front"
            if kind == "tall_oven" and i in (1, 2):
                mat = "appliance_glass"
                fn = f"{n}_{'oven' if i == 1 else 'combi'}"
            els.append(rect(fa0, fa1, depth - 0.02, depth, z0, z1, fn, mat, "panel", plan=False))
    return els


def worktop(name, mat, d0, d1, w0, w1, z_top=WORKTOP_TOP, t=0.03, poly=None):
    if poly is not None:
        return prism(name, mat, "worktop", poly, z_top - t, z_top)
    return box(name, mat, "worktop", d0, d1, w0, w1, z_top - t, z_top)


def stool(prefix, d, w, seat_mat, frame_mat, seat_z=0.65):
    return [
        cyl(prefix + "_seat", seat_mat, "furniture", d, w, 0.19, seat_z - 0.05, seat_z),
        cyl(prefix + "_post", frame_mat, "furniture", d, w, 0.022, 0.02, seat_z - 0.05, plan=False),
        cyl(prefix + "_ring", frame_mat, "furniture", d, w, 0.17, 0.27, 0.29, plan=False),
        cyl(prefix + "_base", frame_mat, "furniture", d, w, 0.20, 0.0, 0.02, plan=False),
    ]


def chair(prefix, d, w, facing, seat_mat, frame_mat):
    """facing: unit vector (dd, dw) the sitter looks toward."""
    fd, fw = facing
    s = 0.22
    els = [box(prefix + "_seat", seat_mat, "furniture", d - s, d + s, w - s, w + s, 0.42, 0.46)]
    # back on the opposite side of facing
    bd, bw = d - fd * s, w - fw * s
    if abs(fd) > 0:
        els.append(box(prefix + "_back", seat_mat, "furniture", bd - 0.02, bd + 0.02, w - s, w + s, 0.46, 0.82, plan=False))
    else:
        els.append(box(prefix + "_back", seat_mat, "furniture", d - s, d + s, bw - 0.02, bw + 0.02, 0.46, 0.82, plan=False))
    for i, (ad, aw) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
        els.append(cyl(f"{prefix}_leg{i + 1}", frame_mat, "furniture", d + ad * (s - 0.03), w + aw * (s - 0.03),
                       0.015, 0.0, 0.42, plan=False))
    return els


def pendant(prefix, d, w, z_center, r, shade_mat, cord_mat="cord", shape="sphere", length=None):
    els = []
    if shape == "sphere":
        els.append(sphere(prefix, shade_mat, "light", d, w, z_center, r))
        top = z_center + r
    elif shape == "dome":
        # shallow dome = flattened sphere
        e = sphere(prefix, shade_mat, "light", d, w, z_center, r)
        e.g["scale"] = [1, 1, 0.55]
        els.append(e)
        top = z_center + r * 0.55
    elif shape == "cyl":
        els.append(cyl(prefix, shade_mat, "light", d, w, r, z_center - 0.12, z_center + 0.12))
        top = z_center + 0.12
    elif shape == "linear":
        L = length
        els.append(box(prefix, shade_mat, "light", d - L / 2, d + L / 2, w - 0.03, w + 0.03, z_center - 0.03, z_center + 0.03))
        top = z_center + 0.03
        for i, dd in enumerate([d - L / 2 + 0.10, d + L / 2 - 0.10]):
            els.append(cyl(f"{prefix}_cord{i + 1}", cord_mat, "light", dd, w, 0.002, top, ksite.CEILING, plan=False))
        return els
    els.append(cyl(prefix + "_cord", cord_mat, "light", d, w, 0.003, top, ksite.CEILING, plan=False))
    els.append(cyl(prefix + "_canopy", cord_mat, "light", d, w, 0.05, ksite.CEILING - 0.02, ksite.CEILING, plan=False))
    return els
