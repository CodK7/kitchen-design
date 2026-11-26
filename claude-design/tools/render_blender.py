"""
Photoreal renders of kitchen-design.glb with Blender 5.3 (bpy module) + Cycles, CPU.

  .venv-blender/Scripts/python render_blender.py <quality> <view[:scene]> [...]
      quality: preview | final
      view:    01-door4 02-door-h 03-island 04-window-wall 05-far-end 06-cutaway 07-evening 08-detail ...
      scene:   day | evening | cooking   (default set per view)

Nothing on disk is changed except the PNGs in claude-design/renders/. Materials are upgraded by name at
render time (the GLB keeps its plain PBR materials). The neighbouring rooms' diagnostic colours in the shell
(teal new walls, pale blue/green floors) are shown in neutral finishes in the renders only.
"""
from __future__ import annotations
import math
import sys
import time
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
GLB = DESIGN / "kitchen-design.glb"
OUT = DESIGN / "renders"
GAS_D = 1.80


def bl(d, w, z):
    """kitchen frame -> Blender world (after the glTF importer's Y-up -> Z-up conversion)."""
    return Vector((1.92 - d, w - 6.37, z))


def hexrgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def kelvin(t):
    """Approximate blackbody colour (linear RGB, normalised)."""
    t = t / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    c = [max(0, min(255, x)) / 255 for x in (r, g, b)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    m = max(lin)
    return [x / m for x in lin]


def lamp(t, sat=0.55):
    """Lamp colour for renders: blackbody colour pulled toward white (sat = how much of the tint is kept)."""
    k = kelvin(t)
    return [1 - sat * (1 - c) for c in k]


# ------------------------------------------------------------------------------------------------
def reset_and_import():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(GLB))
    separate_coplanar_shell()
    for nm in ("wall", "newwall", "beam", "col"):
        recess_coincident_faces(nm)
    sc = bpy.context.scene
    return sc


def separate_coplanar_shell(inset=0.003):
    """Render-only. The site model has 'wall' and 'newwall' faces in the same plane (the corridor wall
    beyond door H); Cycles shades that overlap as black z-fighting. Pull 'newwall' 3 mm inside itself
    so the 'wall' face wins. The GLB itself is not touched."""
    import bmesh
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.name.split(".")[0] != "newwall":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        for v in bm.verts:
            v.co -= v.normal * inset
        bm.to_mesh(ob.data)
        bm.free()


def _clip_area(a, b):
    """Area of the overlap of two convex CCW 2D polygons (Sutherland-Hodgman)."""
    out = a
    for i in range(len(b)):
        p, q = b[i], b[(i + 1) % len(b)]
        side = lambda s: (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0])
        src, out = out, []
        for j in range(len(src)):
            s, e = src[j], src[(j + 1) % len(src)]
            ss, se = side(s), side(e)
            if se >= 0:
                if ss < 0:
                    t = ss / (ss - se)
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif ss >= 0:
                t = ss / (ss - se)
                out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
        if not out:
            return 0.0
    return 0.5 * abs(sum(out[k][0] * out[(k + 1) % len(out)][1] - out[(k + 1) % len(out)][0] * out[k][1] for k in range(len(out))))


def recess_coincident_faces(name, gap=0.0015, tol=5e-4, min_area=1e-4):
    """Render-only. Inside one shell mesh, two wall boxes sometimes overlap with their faces in the same plane
    (the sitting-room wall at d 0.18-0.30 is one). Cycles then shades the doubled face black, because rays leaving
    one face hit its twin. Find such twins and pull the smaller coplanar region 1.5 mm back. The GLB is not touched."""
    import bmesh
    from collections import defaultdict
    ob = bpy.data.objects.get(name)
    if not ob or ob.type != "MESH":
        return 0
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.faces.index_update()
    bm.faces.ensure_lookup_table()
    mw = ob.matrix_world
    nmat = mw.to_3x3().inverted().transposed()
    info = {}
    for f in bm.faces:
        n = (nmat @ f.normal).normalized()
        pts = [mw @ v.co for v in f.verts]
        info[f.index] = (n, n.dot(pts[0]), pts, f.calc_area() * abs(mw.to_3x3().determinant()) ** (2 / 3))
    key = lambda i: tuple(round(c, 3) for c in info[i][0])
    parent = {i: i for i in info}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in bm.edges:
        lf = e.link_faces
        for a in range(len(lf)):
            for b in range(a + 1, len(lf)):
                i, j = lf[a].index, lf[b].index
                if key(i) == key(j) and abs(info[i][1] - info[j][1]) < tol:
                    parent[find(i)] = find(j)
    groups = defaultdict(list)
    for i in info:
        groups[key(i)].append(i)
    pairs = set()
    for idx in groups.values():
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                i, j = idx[a], idx[b]
                if find(i) == find(j) or abs(info[i][1] - info[j][1]) >= tol:
                    continue
                n = info[i][0]
                u = n.orthogonal().normalized()
                v = n.cross(u)
                P = [(p.dot(u), p.dot(v)) for p in info[i][2]]
                Q = [(p.dot(u), p.dot(v)) for p in info[j][2]]
                if _clip_area(P, Q) > min_area:
                    pairs.add(tuple(sorted((find(i), find(j)))))
    if not pairs:
        bm.free()
        return 0
    region_area = defaultdict(float)
    for i in info:
        region_area[find(i)] += info[i][3]
    recess = set()
    for ra, rb in pairs:
        if ra in recess or rb in recess:
            continue
        recess.add(ra if region_area[ra] <= region_area[rb] else rb)
    inv3 = mw.to_3x3().inverted()
    todo = [([bm.faces[i] for i in info if find(i) == r], info[r][0]) for r in recess]
    for faces, n in todo:
        res = bmesh.ops.split(bm, geom=faces, use_only_faces=False)
        verts = {v for g in res["geom"] if isinstance(g, bmesh.types.BMFace) for v in g.verts}
        off = inv3 @ (-n * gap)
        for vtx in verts:
            vtx.co += off
    bm.to_mesh(ob.data)
    bm.free()
    print(f"recess_coincident_faces({name}): {len(pairs)} twin pairs, {len(recess)} regions pulled back {gap * 1000:.1f} mm")
    return len(recess)


def principled(mat):
    if not mat.use_nodes:
        mat.use_nodes = True
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def set_in(node, name, value):
    if node is None:
        return
    s = node.inputs.get(name)
    if s is None:
        return
    try:
        s.default_value = value
    except Exception:
        pass


def shadow_transparent(mat):
    """Glass that lets shadow rays through (thin glass, no caustics needed)."""
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    bsdf = principled(mat)
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs[0])
    nt.links.new(bsdf.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return tr


def add_bump(mat, scale=40.0, strength=0.08, kind="noise"):
    nt = mat.node_tree
    bsdf = principled(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "noise":
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 8.0
    else:
        tex = nt.nodes.new("ShaderNodeTexVoronoi")
        tex.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs[0] if kind == "noise" else tex.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def cut_above(mat, z_cut):
    """Cutaway: everything of this material above z_cut becomes invisible (render only)."""
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
    if src is None:
        return
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    cmp_ = nt.nodes.new("ShaderNodeMath")
    cmp_.operation = "GREATER_THAN"
    cmp_.inputs[1].default_value = z_cut
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], cmp_.inputs[0])
    nt.links.new(cmp_.outputs[0], mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


LOOKS = {
    # name: dict of principled inputs (+ extras)
    "taupe_matt": dict(rough=0.62, spec=0.35, sheen=0.15),
    "taupe_plinth": dict(rough=0.8),
    "cream_gloss": dict(rough=0.16, coat=0.85, coat_rough=0.05),
    "cream_plaster": dict(rough=0.9, bump=("noise", 18.0, 0.05)),
    "stone_edge": dict(rough=0.30, coat=0.25, coat_rough=0.2),
    "stone_top": dict(rough=0.28, coat=0.25, coat_rough=0.2),
    "tile1_marble": dict(rough=0.06, coat=0.6, coat_rough=0.03),
    "tile2_lyra": dict(rough=0.62, bump=("noise", 60.0, 0.04)),
    "limewash": dict(rough=0.95, bump=("noise", 6.0, 0.035)),
    "bronze_brushed": dict(metal=1.0, rough=0.33, aniso=0.6),
    "bronze_dark": dict(metal=1.0, rough=0.42),
    "sink_bronze": dict(metal=1.0, rough=0.28),
    "appliance_champ": dict(metal=0.75, rough=0.30),
    "appliance_glass": dict(rough=0.04, coat=1.0),
    "hob_glass": dict(rough=0.05, coat=1.0),
    "cast_iron": dict(metal=0.5, rough=0.6),
    "leather_cognac": dict(rough=0.5, sheen=0.3),
    "ceramic_cream": dict(rough=0.25, coat=0.6),
    "ceramic_taupe": dict(rough=0.4, coat=0.3),
    "oak_board": dict(rough=0.55),
    "walnut": dict(rough=0.42, coat=0.35, coat_rough=0.22, bump=("noise", 90.0, 0.015)),
    "velvet_seat": dict(rough=0.9, sheen=1.0, bump=("noise", 520.0, 0.02)),
    "velvet_sand": dict(rough=0.9, sheen=1.0, bump=("noise", 520.0, 0.02)),
    "velvet_cream": dict(rough=0.9, sheen=1.0, bump=("noise", 520.0, 0.02)),
    "leaf_green": dict(rough=0.6, sss=0.2),
    "olive_green": dict(rough=0.6, sss=0.2),
    "lemon": dict(rough=0.4, sss=0.15),
    "canvas_horizon": dict(rough=0.92),
    "canvas_art": dict(rough=0.92),
}
GLASS = {
    "glass_reeded": dict(color="#F6EEDF", rough=0.22, ior=1.5),
    "glass_clear": dict(color="#FFFFFF", rough=0.0, ior=1.5),
    "glass_amber": dict(color="#F3E2C4", rough=0.10, ior=1.5),
}
SHELL_LOOK = {   # neutral finishes for the shell's diagnostic colours (render only)
    "wall": "#EFE8DD", "newwall": "#EFE8DD", "beam": "#F1ECE4", "col": "#EFE8DD",
    "outside": "#D9CDBB", "dining": "#D9CDBB", "kitchen": "#D9CDBB", "wet": "#D9CDBB",
    "ctx": "#E6E1D8", "stair": "#CFC6B8",
}

# light groups by node-name prefix -> (material colour K, base strength), strength per scene
LIGHT_GROUPS = {
    "light_up": (2700, 7.0), "light_toe": (2700, 6.0), "light_island_slab": (2700, 6.0),
    "light_under_wallcab": (3000, 12.0), "light_wallcab": (2700, 10.0),
    "light_hood_task": (3000, 14.0), "light_line_B4_diffuser": (3000, 16.0), "light_pendant": (2400, 25.0),
    "light_down": (2700, 30.0), "light_painting_lens": (2700, 14.0), "light_shelf_hood": (2700, 9.0),
}
SCENE_LEVEL = {
    "day": {"light_up": 0.0, "light_toe": 0.0, "light_island_slab": 0.0, "light_under_wallcab": 0.3,
            "light_wallcab": 0.35, "light_hood_task": 0.0, "light_line_B4_diffuser": 0.0,
            "light_pendant": 0.0, "light_down": 0.0, "light_painting_lens": 0.0, "light_shelf_hood": 0.0},
    "evening": {"light_up": 1.0, "light_toe": 0.7, "light_island_slab": 0.8, "light_under_wallcab": 0.6,
                "light_wallcab": 1.0, "light_hood_task": 0.0, "light_line_B4_diffuser": 0.6,
                "light_pendant": 0.6, "light_down": 0.15, "light_painting_lens": 0.8, "light_shelf_hood": 0.8},
    "cooking": {"light_up": 0.4, "light_toe": 0.0, "light_island_slab": 0.2, "light_under_wallcab": 1.0,
                "light_wallcab": 0.5, "light_hood_task": 1.0, "light_line_B4_diffuser": 0.8,
                "light_pendant": 0.8, "light_down": 1.0, "light_painting_lens": 0.0, "light_shelf_hood": 0.4},
}


def group_of(name):
    for g in sorted(LIGHT_GROUPS, key=len, reverse=True):
        if name.startswith(g):
            return g
    return None


def upgrade_materials(scene_kind, cutaway=False):
    for mat in list(bpy.data.materials):
        b = principled(mat)
        if b is None:
            continue
        nm = mat.name
        if nm in LOOKS:
            L = LOOKS[nm]
            set_in(b, "Roughness", L.get("rough", 0.5))
            set_in(b, "Metallic", L.get("metal", 0.0))
            if "spec" in L:
                set_in(b, "Specular IOR Level", L["spec"])
            if "coat" in L:
                set_in(b, "Coat Weight", L["coat"])
                set_in(b, "Coat Roughness", L.get("coat_rough", 0.05))
            if "sheen" in L:
                set_in(b, "Sheen Weight", L["sheen"])
                set_in(b, "Sheen Roughness", 0.6)
            if "aniso" in L:
                set_in(b, "Anisotropic", L["aniso"])
            if "sss" in L:
                set_in(b, "Subsurface Weight", L["sss"])
            if "bump" in L:
                k, s, st = L["bump"]
                add_bump(mat, s, st, k)
        elif nm in GLASS:
            G = GLASS[nm]
            set_in(b, "Base Color", (*hexrgb(G["color"]), 1.0))
            set_in(b, "Alpha", 1.0)
            set_in(b, "Transmission Weight", 1.0)
            set_in(b, "Roughness", G["rough"])
            set_in(b, "IOR", G["ior"])
            mat.blend_method = "HASHED" if hasattr(mat, "blend_method") else None
            shadow_transparent(mat)
        elif nm == "glass":   # shell window panes: thin clear glass
            nt = mat.node_tree
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            tr.inputs["Color"].default_value = (0.92, 0.95, 0.95, 1)
            gl = nt.nodes.new("ShaderNodeBsdfGlossy")
            gl.inputs["Roughness"].default_value = 0.0
            fr = nt.nodes.new("ShaderNodeFresnel")
            fr.inputs["IOR"].default_value = 1.5
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(fr.outputs[0], mix.inputs[0])
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(gl.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
        elif nm in SHELL_LOOK:
            set_in(b, "Base Color", (*hexrgb(SHELL_LOOK[nm]), 1.0))
            set_in(b, "Roughness", 0.9)
            if nm in ("wall", "newwall", "beam", "col"):
                add_bump(mat, 6.0, 0.03)
        if cutaway and nm in ("wall", "newwall", "beam", "col", "glass", "limewash", "ctx"):
            cut_above(mat, 2.45)

    # per-group emissive materials for light objects
    made = {}
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.name.startswith("light_"):
            continue
        g = group_of(ob.name)
        if g is None or not ob.data.materials:
            continue
        base = ob.data.materials[0]
        if base is None or not base.name.startswith("light_"):
            continue
        key = (g, base.name)
        if key not in made:
            m = base.copy()
            m.name = f"{base.name}__{g}"
            bb = principled(m)
            K, s = LIGHT_GROUPS[g]
            col = lamp(K)
            lvl = SCENE_LEVEL[scene_kind].get(g, 0.0)
            set_in(bb, "Base Color", (*hexrgb("#F2ECE2"), 1.0))
            set_in(bb, "Emission Color", (*col, 1.0))
            set_in(bb, "Emission Strength", s * lvl)
            made[key] = m
        ob.data.materials[0] = made[key]


def add_ceiling(cutaway=False):
    if cutaway:
        return
    bpy.ops.mesh.primitive_plane_add(size=1, location=(1.0, -1.5, 3.199))
    c = bpy.context.active_object
    c.name = "render_ceiling"
    c.scale = (15.0, 11.0, 1)
    c.rotation_euler = (math.pi, 0, 0)     # face down
    m = bpy.data.materials.new("render_ceiling")
    m.use_nodes = True
    b = principled(m)
    set_in(b, "Base Color", (*hexrgb("#F3EEE6"), 1))
    set_in(b, "Roughness", 0.95)
    c.data.materials.append(m)


def area(name, loc, rot, size, color, power, shape="RECTANGLE", size_y=None, portal=False, spread=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = shape
    ld.size = size
    if size_y is not None:
        ld.size_y = size_y
    ld.color = color
    ld.energy = power
    if portal:
        try:
            ld.cycles.is_portal = True
        except Exception:
            pass
    if spread is not None:
        ld.spread = spread
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.context.scene.collection.objects.link(ob)
    return ob


def spot(name, loc, color, power, angle=60, blend=0.4, radius=0.03, aim=None):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.color = color
    ld.energy = power
    ld.spot_size = math.radians(angle)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    bpy.context.scene.collection.objects.link(ob)
    if aim is None:
        ob.rotation_euler = (0, 0, 0)   # spot points down -Z by default
    else:
        d = (aim - loc).normalized()
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def point(name, loc, color, power, radius=0.03):
    ld = bpy.data.lights.new(name, "POINT")
    ld.color = color
    ld.energy = power
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    bpy.context.scene.collection.objects.link(ob)
    return ob


GROUND_HEX = __import__("os").environ.get("KD_GROUND", "#B8AE9F")
GROUND_STRENGTH = float(__import__("os").environ.get("KD_GROUND_S", "2.0"))


def setup_world(kind, camera_ground=False):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    if kind == "day":
        # soft overcast north sky: brighter near the horizon
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (*hexrgb("#E9EEF0"), 1)
        ramp.color_ramp.elements[1].position = 0.6
        ramp.color_ramp.elements[1].color = (*hexrgb("#B9CAD6"), 1)
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 12.0
        if camera_ground:
            # perspective cutaways look down through the windows, below the horizon, where the bright sky reads as a white
            # sheet. Camera rays only see a quiet warm ground there; the light in the room is unchanged.
            out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
            gnd = nt.nodes.new("ShaderNodeBackground")
            gnd.inputs["Color"].default_value = (*hexrgb(GROUND_HEX), 1)
            gnd.inputs["Strength"].default_value = GROUND_STRENGTH
            below = nt.nodes.new("ShaderNodeMath")
            below.operation = "LESS_THAN"
            below.inputs[1].default_value = 0.0
            nt.links.new(sep.outputs["Z"], below.inputs[0])
            lp = nt.nodes.new("ShaderNodeLightPath")
            fac = nt.nodes.new("ShaderNodeMath")
            fac.operation = "MULTIPLY"
            nt.links.new(below.outputs[0], fac.inputs[0])
            nt.links.new(lp.outputs["Is Camera Ray"], fac.inputs[1])
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(fac.outputs[0], mix.inputs[0])
            nt.links.new(bg.outputs[0], mix.inputs[1])
            nt.links.new(gnd.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        bg.inputs["Color"].default_value = (*hexrgb("#1D2635"), 1)
        bg.inputs["Strength"].default_value = 0.25 if kind == "evening" else 0.6


def setup_lights(kind, design):
    day = kind == "day"
    # window portals (north light)
    wb = ((2.71 + 4.21) / 2, 1.85)
    area("portal_big", bl(wb[0], -0.13, wb[1]), (math.radians(-90), 0, 0), 1.50, (1, 1, 1), 0, size_y=1.70, portal=True)
    area("portal_slot", bl(6.325, -0.13, 1.25), (math.radians(-90), 0, 0), 1.20, (1, 1, 1), 0, size_y=0.50, portal=True)
    # a soft fill from the big hall side (its own windows), daytime only
    if day:
        area("hall_fill", bl(-2.5, 6.0, 2.9), (0, 0, 0), 4.0, kelvin(6200), 400.0, size_y=4.0)
    lv = SCENE_LEVEL[kind]
    k27, k24, k30 = lamp(2700), lamp(2400), lamp(3000)
    # the big hall beyond door H has its own lamps at night: a dim warm glow so the opening is not a void
    if not day:
        area("hall_evening", bl(-2.5, 5.0, 3.0), (0, 0, 0), 3.0, lamp(3000), 90.0, size_y=3.0)
        area("lobby_evening", bl(6.3, 6.2, 3.0), (0, 0, 0), 1.5, lamp(3000), 25.0, size_y=1.5)
    # downlights
    for i, (d, w) in enumerate(design["downlights"], 1):
        p = lv["light_down"]
        if p > 0:
            spot(f"lamp_down_{i}", bl(d, w, 3.055), k27, 55.0 * p, angle=55, blend=0.5)
    # pendants: a warm point inside each shade
    for i, d in enumerate(design["pendants_d"], 1):
        p = lv["light_pendant"]
        if p > 0:
            point(f"lamp_pendant_{i}", bl(d, 2.42, 1.80), k24, 22.0 * p, radius=0.04)
    # light line under B4 (downward)
    if lv["light_line_B4_diffuser"] > 0:
        area("lamp_line_B4", bl(5.145, 2.125, 2.705), (0, 0, math.radians(90)), 3.60, k30, 120.0 * lv["light_line_B4_diffuser"],
             size_y=0.035)
    # under-cabinet task strip
    if lv["light_under_wallcab"] > 0:      # (d0, d1, w0, w1) of each strip, 0.255 from its wall, just under the 1.51 line
        for nm, (d0, d1, w0, w1) in {"window": (4.24, 6.91, 0.24, 0.27), "hood": (0.37, 1.23, 0.24, 0.27),
                                     "hall": (0.24, 0.27, 0.37, 2.98), "end": (6.99, 7.02, 1.59, 2.35)}.items():
            ln = max(d1 - d0, w1 - w0)
            area(f"lamp_under_wallcab_{nm}", bl((d0 + d1) / 2, (w0 + w1) / 2, 1.505), (0, 0, 0), d1 - d0, k30,
                 55.0 / 2.05 * ln * lv["light_under_wallcab"], size_y=w1 - w0)
    # hood task
    if lv["light_hood_task"] > 0:
        area("lamp_hood", bl(GAS_D, 0.28, 1.605), (0, 0, 0), 0.75, k30, 45.0 * lv["light_hood_task"], size_y=0.33)
    # uplights on the 2.35 tops (facing up -> ceiling glow)
    if lv["light_up"] > 0:
        for nm, (d0, d1, w0, w1) in {"wallcab": (4.24, 6.91, 0.05, 0.30), "wallcab_hood": (0.37, 1.23, 0.05, 0.30),
                                     "wallcab_hall": (0.05, 0.30, 0.05, 2.98), "tall": (7.00, 7.20, 0.06, 0.70),
                                     "heater": (0.05, 0.48, 3.05, 3.55)}.items():
            area(f"lamp_up_{nm}", bl((d0 + d1) / 2, (w0 + w1) / 2, 2.37), (math.pi, 0, 0), abs(d1 - d0), k27,
                 40.0 * lv["light_up"] * abs(d1 - d0), size_y=abs(w1 - w0))
    # picture lights
    if lv["light_painting_lens"] > 0:
        pc = (design["painting"]["d0"] + design["painting"]["d1"]) / 2
        spot("lamp_painting", bl(pc, 5.40, 1.88), k27, 16.0 * lv["light_painting_lens"], angle=90, blend=0.8,
             aim=bl(pc, 5.55, 1.45))
    # hood-side shelves: a warm line under each board, washing the vessels below
    if lv.get("light_shelf_hood", 0) > 0:
        sh = design["shelf"]
        for side in [k for k in ("left", "right") if k in sh]:
            s0, s1 = sh[side]
            for k, top in enumerate(sh["tops"], 1):
                area(f"lamp_shelf_{side}_{k}", bl((s0 + s1) / 2, 0.195, top - 0.032), (0, 0, 0), s1 - s0 - 0.04, k27,
                     3.0 * lv["light_shelf_hood"], size_y=0.015)


def camera(name, pos, target, fov_h=60.0, ortho=None, shift=(0, 0)):
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = "HORIZONTAL"
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    else:
        cd.angle = math.radians(fov_h)
    cd.shift_x, cd.shift_y = shift
    cd.clip_start = 0.05
    cd.clip_end = 100
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    p, t = bl(*pos), bl(*target)
    ob.location = p
    ob.rotation_euler = (t - p).normalized().to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = ob
    return ob


WB_EVE = float(__import__('os').environ.get('KD_WB', '4600'))

VIEWS = {
    # name: (pos d,w,z), (target), fov_h, default scene, extra
    "01-door4": ((5.12, 4.98, 1.62), (1.4, 1.9, 1.05), 72, "day", {}),
    "02-door-h": ((0.14, 5.36, 1.60), (4.3, 2.45, 1.15), 72, "day", {}),
    "03-island": ((3.05, 4.25, 1.22), (3.75, 2.30, 0.80), 68, "evening", {}),
    "04-window-wall": ((2.95, 4.60, 1.52), (3.25, 0.0, 1.38), 74, "day", {"exposure": 0.35}),   # facing the window: lift the room a little
    "05-far-end": ((3.75, 3.95, 1.62), (7.26, 1.85, 1.25), 66, "day", {"exposure": 0.35}),
    "06-cutaway": ((3.63, 2.78, 13.0), (3.63, 2.78, 0.0), 0, "day", {"ortho": 10.0, "cutaway": True}),   # whole room + wall poche
    "07-evening": ((6.15, 3.50, 1.58), (1.0, 2.05, 1.10), 70, "evening", {}),
    "08-detail": ((1.22, 3.55, 1.10), (2.15, 2.70, 0.80), 50, "evening", {}),
    "08b-detail": ((4.55, 1.55, 1.45), (5.45, 0.17, 1.90), 55, "evening", {}),   # the lit glass display cabinet (the lantern niche came out)
    "09-cooking": ((2.30, 3.40, 1.65), (1.60, 0.20, 1.05), 70, "cooking", {}),
    "10-oblique": ((-0.6, 7.6, 7.0), (3.9, 2.0, 0.4), 44, "day", {"cutaway": True, "exposure": -0.3}),   # keep the beige floor beige
    "11-bench": ((4.60, 3.62, 1.32), (2.50, 5.45, 0.80), 66, "evening", {}),
    # owner, 2026-11-20: the new wall cupboards and the corner unit
    "12-sink-wall": ((3.70, 3.75, 1.62), (0.30, 1.05, 1.55), 70, "evening", {}),
    # owner, 2026-11-21 ("it can never open"): the corner unit seen square to its door, folded back 125°, shelves inside
    "13-corner": ((4.75, 2.85, 1.65), (7.05, 0.80, 1.30), 74, "day", {"exposure": 0.3, "open_corner": 125}),
}


def _prism(name, pts, z0, z1, mat):
    """A vertical prism from a plan polygon (kitchen d, w) in Blender world coordinates."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    lo = [bm.verts.new(bl(d, w, z0)) for d, w in pts]
    hi = [bm.verts.new(bl(d, w, z1)) for d, w in pts]
    bm.faces.new(lo)
    bm.faces.new(hi)
    n = len(pts)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def open_corner_unit(design, deg):
    """Owner, 2026-11-21: show the corner unit's door folded back and its shelves, to prove it opens."""
    tu = design["tall_unit"]
    hd, hw = tu["hinge"]
    piv = bl(hd, hw, 0.0)
    rot = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-deg), 4, "Z") @ Matrix.Translation(-piv)
    for ob in bpy.data.objects:
        if ob.name.startswith(("tall_end_wall_01_front", "tall_end_wall_01_pull")):
            ob.matrix_world = rot @ ob.matrix_world
    inner = bpy.data.materials.new("corner_interior")
    inner.use_nodes = True
    bsdf = inner.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*hexrgb("#E8DFD0"), 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    t = 0.018
    d0, d1, fw = tu["d0"] + t, tu["d1"] - t, hw
    car = bpy.data.objects.get("tall_end_wall_01")
    cutter = _prism("corner_cutter", [(d0, t), (d1, t), (d1, fw + 0.50), (d0, fw + 0.30)], 0.15 + t, 2.35 - t, inner)
    mod = car.modifiers.new("hollow", "BOOLEAN")
    mod.operation, mod.object = "DIFFERENCE", cutter
    try:
        mod.solver = "EXACT"
    except Exception:
        pass
    bpy.context.view_layer.objects.active = car
    car.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # the inside faces of the carcass in the light interior finish
    car.data.materials.append(inner)
    idx = len(car.data.materials) - 1
    for poly in car.data.polygons:
        c = car.matrix_world @ poly.center
        d, w = 1.92 - c.x, c.y + 6.37
        if d0 - 1e-3 <= d <= d1 + 1e-3 and t - 1e-3 <= w and 0.15 + t - 1e-3 <= c.z <= 2.35 - t + 1e-3:
            poly.material_index = idx
    # triangular shelves, set back 40 mm from the door line
    back = 0.06 * 2 ** 0.5
    front = lambda d: hw + (d - tu["d0"]) - back
    for k, z in enumerate((0.55, 0.98, 1.51, 1.93)):
        _prism(f"corner_shelf_{k}", [(d0, t), (d1, t), (d1, front(d1)), (d0, front(d0))], z, z + 0.018, inner)
    # a few things on the shelves, so it reads as storage
    jar = bpy.data.materials.new("corner_jars")
    jar.use_nodes = True
    jb = jar.node_tree.nodes.get("Principled BSDF")
    jb.inputs["Base Color"].default_value = (*hexrgb("#CDBBA0"), 1.0)
    jb.inputs["Roughness"].default_value = 0.35
    for z, items in ((0.568, ((7.10, 0.25, 0.30), (7.16, 0.55, 0.22))), (0.998, ((7.05, 0.20, 0.16), (7.15, 0.45, 0.20), (7.08, 0.62, 0.14))),
                     (1.528, ((7.12, 0.30, 0.24), (7.05, 0.58, 0.18))), (1.948, ((7.12, 0.40, 0.20),))):
        for d, w, h in items:
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.045, depth=h, location=bl(d, w, z + h / 2))
            bpy.context.active_object.data.materials.append(jar)
    print(f"corner unit opened {deg} deg, hollowed, 4 shelves", flush=True)


def render(view, scene_kind, quality, design):
    pos, tgt, fov, default_scene, extra = VIEWS[view]
    scene_kind = scene_kind or default_scene
    sc = reset_and_import()
    cut = extra.get("cutaway", False)
    upgrade_materials(scene_kind, cutaway=cut)
    add_ceiling(cutaway=cut)
    setup_world("day" if (cut or scene_kind == "day") else scene_kind, camera_ground=cut and not extra.get("ortho"))
    setup_lights(scene_kind, design)
    if cut:
        area("cut_key", bl(3.6, 2.8, 9.0), (0, 0, 0), 9.0, kelvin(5200), 900.0, size_y=7.0)
    if extra.get("open_corner"):
        open_corner_unit(design, extra["open_corner"])
    cam = camera("cam", pos, tgt, fov, ortho=extra.get("ortho"))
    if extra.get("ortho"):
        cam.rotation_euler = (0.0, 0.0, math.pi)      # window wall at the top, d to the right (like the plan)
    if cut:
        for ob in bpy.data.objects:
            if ob.name.startswith(("light_down", "light_line_B4")) or ob.name.endswith(("_cord", "_rose", "_cap"))                     or (ob.name.startswith("light_pendant") and extra.get("ortho")):
                ob.hide_render = True
    r = sc.render
    r.engine = "CYCLES"
    sc.cycles.device = "CPU"
    final = quality == "final"
    r.resolution_x, r.resolution_y = (1920, 1200) if final else (720, 450)
    r.resolution_percentage = 100
    sc.cycles.samples = int(__import__("os").environ.get("KD_SAMPLES", 256 if final else 40))   # KD_SAMPLES: faster finals
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02 if final else 0.05
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 10
    sc.cycles.diffuse_bounces = 5
    sc.cycles.glossy_bounces = 5
    sc.cycles.transmission_bounces = 10
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 8.0
    sc.cycles.blur_glossy = 1.0
    try:
        sc.view_settings.view_transform = "AgX"
        for look in ("AgX - Medium High Contrast", "Medium High Contrast", "AgX - Base Contrast"):
            try:
                sc.view_settings.look = look
                break
            except Exception:
                continue
    except Exception:
        pass
    sc.view_settings.exposure = {"day": 0.25, "evening": -0.4, "cooking": -0.15}[scene_kind] + extra.get("exposure", 0.0)
    if cut:
        sc.view_settings.exposure = -1.0 + extra.get("exposure", 0.0)
    try:
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature = {"day": 6300.0, "evening": WB_EVE, "cooking": WB_EVE + 100}[scene_kind]
        if scene_kind != "day":
            sc.view_settings.white_balance_tint = float(__import__('os').environ.get('KD_TINT', '-10'))
        print("wb tint", sc.view_settings.white_balance_tint)
    except Exception as ex:
        print("no white balance:", ex)
    for ob in bpy.data.objects:
        if ob.name.startswith(("stair",)) and cut:
            ob.hide_render = True
    OUT.mkdir(exist_ok=True)
    tag = "" if scene_kind == default_scene else f"-{scene_kind}"
    out = OUT / (f"{view}{tag}.png" if final else f"_preview-{view}{tag}.png")
    border = __import__('os').environ.get("KD_BORDER")       # test crops: "x0,x1,y0,y1" in pixels, y from the top
    if border:
        x0, x1, y0, y1 = (float(t) for t in border.split(","))
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_max_x = x0 / r.resolution_x, x1 / r.resolution_x
        r.border_min_y, r.border_max_y = 1 - y1 / r.resolution_y, 1 - y0 / r.resolution_y
        sc.cycles.samples = int(__import__('os').environ.get("KD_SAMPLES", sc.cycles.samples))
        out = out.with_name("_crop-" + out.name)
    r.filepath = str(out)
    r.image_settings.file_format = "PNG"
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"rendered {out.name} in {time.time() - t0:.0f} s", flush=True)
    return out


if __name__ == "__main__":
    import json
    design = json.loads((TOOLS / "_build" / "design.json").read_text())
    quality = sys.argv[1]
    for arg in sys.argv[2:]:
        v, _, s = arg.partition(":")
        render(v, s or None, quality, design)
