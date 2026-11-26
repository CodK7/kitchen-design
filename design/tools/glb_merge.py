"""
Merge two GLB files at the glTF level, without re-processing any geometry.

The shell's buffers, accessors, meshes and materials are copied byte for byte, so the shell geometry in
the result is identical to base-shell.glb. The design is appended after it. The scene gets two group
nodes: SHELL_base (the original top-level nodes) and KITCHEN_design (the design's top-level nodes).
"""
from __future__ import annotations
import json
import struct
from pathlib import Path


def read_glb(path):
    data = Path(path).read_bytes()
    magic, version, length = struct.unpack("<4sII", data[:12])
    assert magic == b"glTF" and version == 2, path
    pos, J, B = 12, None, b""
    while pos < length:
        clen, ctype = struct.unpack("<II", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + clen]
        if ctype == 0x4E4F534A:
            J = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            B = chunk
        pos += 8 + clen
    return J, B


def write_glb(path, J, B):
    js = json.dumps(J, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    B = B + b"\x00" * ((4 - len(B) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(B)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(B), 0x004E4942) + B)


def merge_glb(shell_path, design_path, out_path, shell_group="SHELL_base", design_group="KITCHEN_design"):
    J1, B1 = read_glb(shell_path)
    J2, B2 = read_glb(design_path)
    B1 = B1 + b"\x00" * ((8 - len(B1) % 8) % 8)
    off_bytes = len(B1)
    keys = ("accessors", "bufferViews", "meshes", "materials", "nodes", "images", "textures", "samplers")
    off = {k: len(J1.get(k, [])) for k in keys}
    J = json.loads(json.dumps(J1))
    for k in keys:
        J.setdefault(k, [])
    for bv in J2.get("bufferViews", []):
        bv = dict(bv, buffer=0, byteOffset=bv.get("byteOffset", 0) + off_bytes)
        J["bufferViews"].append(bv)
    for a in J2.get("accessors", []):
        a = dict(a)
        if "bufferView" in a:
            a["bufferView"] += off["bufferViews"]
        J["accessors"].append(a)
    for im in J2.get("images", []):
        im = dict(im)
        if "bufferView" in im:
            im["bufferView"] += off["bufferViews"]
        J["images"].append(im)
    for s in J2.get("samplers", []):
        J["samplers"].append(dict(s))
    for t in J2.get("textures", []):
        t = dict(t)
        if "source" in t:
            t["source"] += off["images"]
        if "sampler" in t:
            t["sampler"] += off["samplers"]
        J["textures"].append(t)
    for m in J2.get("materials", []):
        m = json.loads(json.dumps(m))
        for holder in (m, m.get("pbrMetallicRoughness", {})):
            for tk in ("baseColorTexture", "metallicRoughnessTexture", "normalTexture", "occlusionTexture", "emissiveTexture"):
                if tk in holder:
                    holder[tk]["index"] += off["textures"]
        J["materials"].append(m)
    for me in J2.get("meshes", []):
        me = json.loads(json.dumps(me))
        for p in me["primitives"]:
            p["attributes"] = {k: v + off["accessors"] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] += off["accessors"]
            if "material" in p:
                p["material"] += off["materials"]
        J["meshes"].append(me)
    for n in J2.get("nodes", []):
        n = dict(n)
        if "mesh" in n:
            n["mesh"] += off["meshes"]
        if "children" in n:
            n["children"] = [c + off["nodes"] for c in n["children"]]
        J["nodes"].append(n)
    s1 = J1["scenes"][J1.get("scene", 0)]["nodes"]
    s2 = [i + off["nodes"] for i in J2["scenes"][J2.get("scene", 0)]["nodes"]]
    J["nodes"].append({"name": shell_group, "children": s1})
    J["nodes"].append({"name": design_group, "children": s2})
    n = len(J["nodes"])
    J["scenes"] = [{"name": "kitchen-design", "nodes": [n - 2, n - 1]}]
    J["scene"] = 0
    used = set(J1.get("extensionsUsed", [])) | set(J2.get("extensionsUsed", []))
    if used:
        J["extensionsUsed"] = sorted(used)
    for k in keys:
        if not J[k]:
            del J[k]
    J["buffers"] = [{"byteLength": len(B1) + len(B2)}]
    J.setdefault("asset", {})["generator"] = "kitchen-design glb_merge (shell copied unchanged) + trimesh"
    write_glb(out_path, J, B1 + B2)
    return out_path


def shell_identical(shell_path, merged_path, shell_group="SHELL_base"):
    """True if every shell mesh in the merged file reads back the same bytes as in base-shell.glb."""
    J1, B1 = read_glb(shell_path)
    J, B = read_glb(merged_path)

    def acc_bytes(J, B, i):
        a = J["accessors"][i]
        bv = J["bufferViews"][a["bufferView"]]
        comp = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[a["componentType"]]
        ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", comp * ncomp)
        return b"".join(B[start + k * stride: start + k * stride + comp * ncomp] for k in range(a["count"]))

    group = next(n for n in J["nodes"] if n.get("name") == shell_group)
    names1 = {n.get("name"): n for n in J1["nodes"]}
    ok, checked = True, 0
    todo, seen = list(group["children"]), []
    while todo:
        i = todo.pop()
        seen.append(i)
        todo += J["nodes"][i].get("children", [])
    for ci in seen:
        n = J["nodes"][ci]
        n1 = names1[n["name"]]
        for key in ("translation", "rotation", "scale", "matrix"):
            if n.get(key) != n1.get(key):
                ok = False
        if "mesh" not in n:
            continue
        m, m1 = J["meshes"][n["mesh"]], J1["meshes"][n1["mesh"]]
        for p, p1 in zip(m["primitives"], m1["primitives"]):
            for att in p1["attributes"]:
                ok &= acc_bytes(J, B, p["attributes"][att]) == acc_bytes(J1, B1, p1["attributes"][att])
            if "indices" in p1:
                ok &= acc_bytes(J, B, p["indices"]) == acc_bytes(J1, B1, p1["indices"])
        checked += 1
    return ok, checked
