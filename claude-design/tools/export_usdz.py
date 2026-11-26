"""Export claude-design/kitchen-design.usdz with the owner's shell inside it UNCHANGED.

  .venv-blender/Scripts/python export_usdz.py

Brief 3.1: "base-shell.usdz ... Your final USDZ must contain this shell unchanged." So the package is assembled, not re-exported:

  kitchen-design.usda   root layer (first file, as the USDZ spec asks). defaultPrim /NorthLantern, Y up, metres.
                         /NorthLantern/Home    references base-shell.usda   (the owner's shell)
                         /NorthLantern/Kitchen references kitchen.usdc     (the new kitchen)
  base-shell.usda       copied byte for byte out of the owner's base-shell.usdz (SHA-256 checked below)
  kitchen.usdc + textures/   the kitchen only (KITCHEN_design in kitchen-design.glb), written by Blender's USD exporter
                         with UsdPreviewSurface materials

Step 1 runs inside bpy (Blender's exporter). Step 2 runs in a separate process with Pixar's usd-core (pxr), which assembles the
zip (stored, every file 64-byte aligned) and then opens the result to prove it: both prims compose, the shell layer's hash matches
the original, and Pixar's UsdValidation validators (including the usdz package checks) report no errors.
"""
from __future__ import annotations
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DESIGN = TOOLS.parent
ROOT = DESIGN.parent
WORK = TOOLS / "_build" / "usd"
OUT = DESIGN / "kitchen-design.usdz"

ROOT_LAYER = """#usda 1.0
(
    defaultPrim = "NorthLantern"
    doc = "North Lantern kitchen. /NorthLantern/Home is the owner's base-shell.usda, included unchanged; /NorthLantern/Kitchen is the new kitchen."
    metersPerUnit = 1
    upAxis = "Y"
)

def Xform "NorthLantern" (
    kind = "assembly"
)
{
    def "Home" (
        prepend references = @./base-shell.usda@
    )
    {
    }

    def "Kitchen" (
        prepend references = @./kitchen.usdc@</Kitchen>
    )
    {
    }
}
"""


def step1_blender():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(DESIGN / "kitchen-design.glb"))
    top = bpy.data.objects["KITCHEN_design"]
    keep = {top, *top.children_recursive}
    for ob in bpy.data.objects:
        ob.select_set(ob in keep)
    WORK.mkdir(parents=True, exist_ok=True)
    tmp = WORK / "kitchen.usdz"
    bpy.ops.wm.usd_export(filepath=str(tmp), selected_objects_only=True, export_materials=True,
                          generate_preview_surface=True, export_uvmaps=True, export_normals=True, root_prim_path="/Kitchen",
                          convert_orientation=True, export_global_forward_selection="NEGATIVE_Z", export_global_up_selection="Y",
                          usdz_downscale_size="KEEP")
    print("kitchen objects:", len(keep), "->", tmp, tmp.stat().st_size // 1024, "KB")


def _aligned_write(zf: zipfile.ZipFile, name: str, data: bytes):
    """Store one file so its data starts on a 64-byte boundary (USDZ spec), padding with a 0x1986 extra field."""
    zi = zipfile.ZipInfo(name, date_time=(2026, 11, 20, 0, 0, 0))
    zi.compress_type = zipfile.ZIP_STORED
    offset = zf.fp.tell()
    base = offset + 30 + len(name.encode())
    pad = (-(base + 4)) % 64
    zi.extra = b"\x86\x19" + pad.to_bytes(2, "little") + b"\0" * pad
    zf.writestr(zi, data)


def step2_package():
    from pxr import Sdf, Usd, UsdGeom, UsdUtils
    shell_src = zipfile.ZipFile(ROOT / "base-shell.usdz")
    shell_bytes = shell_src.read("base-shell.usda")
    kit = zipfile.ZipFile(WORK / "kitchen.usdz")
    names = kit.namelist()
    kroot = names[0]
    assert kroot.endswith((".usdc", ".usd", ".usda")), kroot
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as zf:
        _aligned_write(zf, "kitchen-design.usda", ROOT_LAYER.encode())
        _aligned_write(zf, "base-shell.usda", shell_bytes)
        _aligned_write(zf, "kitchen.usdc", kit.read(kroot))
        for n in names[1:]:
            _aligned_write(zf, n, kit.read(n))
    OUT.write_bytes(buf.getvalue())

    # ---- proof ----
    z = zipfile.ZipFile(OUT)
    first = z.infolist()[0].filename
    aligned = all((i.header_offset + 30 + len(i.filename.encode()) + len(i.extra)) % 64 == 0 for i in z.infolist())
    stored = all(i.compress_type == zipfile.ZIP_STORED for i in z.infolist())
    h_orig = hashlib.sha256(shell_bytes).hexdigest()
    h_pkg = hashlib.sha256(z.read("base-shell.usda")).hexdigest()
    stage = Usd.Stage.Open(str(OUT))
    home = stage.GetPrimAtPath("/NorthLantern/Home")
    kitchen = stage.GetPrimAtPath("/NorthLantern/Kitchen")
    meshes = lambda p: sum(1 for q in Usd.PrimRange(p) if q.IsA(UsdGeom.Mesh))
    # Pixar's validators (USD 26 replaced usdchecker's ComplianceChecker with UsdValidation): all of them, incl. the usdz package ones
    from pxr import UsdValidation
    reg = UsdValidation.ValidationRegistry()
    found = UsdValidation.ValidationContext(reg.GetOrLoadAllValidators()).Validate(stage)
    kind = lambda e: str(e.GetType()).rsplit(".", 1)[-1]
    msg = lambda e: f"{e.GetName()}: {e.GetMessage()}"[:220]
    errors = [msg(e) for e in found if kind(e) == "Error"]
    warnings = [msg(e) for e in found if kind(e) == "Warn"]
    failed = []
    # the shell's points must sit exactly where base-shell.usdz puts them
    ref = Usd.Stage.Open(str(ROOT / "base-shell.usdz"))
    same_pts = True
    for p in Usd.PrimRange(ref.GetPrimAtPath("/Home")):
        if p.IsA(UsdGeom.Mesh):
            q = stage.GetPrimAtPath(str(p.GetPath()).replace("/Home", "/NorthLantern/Home", 1))
            a = UsdGeom.Mesh(p).GetPointsAttr().Get()
            b = UsdGeom.Mesh(q).GetPointsAttr().Get() if q else None
            same_pts &= b is not None and list(a) == list(b)
    bbox = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_]).ComputeWorldBound(kitchen).ComputeAlignedRange()
    proof = dict(
        file=str(OUT.relative_to(DESIGN)), size_kb=OUT.stat().st_size // 1024, root_layer=first, files=len(z.infolist()),
        stored_uncompressed=stored, aligned_64=aligned,
        shell_sha256_original=h_orig, shell_sha256_in_package=h_pkg, shell_byte_identical=h_orig == h_pkg,
        shell_points_identical=same_pts,
        default_prim=stage.GetDefaultPrim().GetPath().pathString, up_axis=UsdGeom.GetStageUpAxis(stage),
        meters_per_unit=UsdGeom.GetStageMetersPerUnit(stage),
        shell_meshes=meshes(home), kitchen_meshes=meshes(kitchen),
        kitchen_bbox_min=[round(v, 3) for v in bbox.GetMin()], kitchen_bbox_max=[round(v, 3) for v in bbox.GetMax()],
        validators_run=len(reg.GetOrLoadAllValidators()), validation_errors=errors, validation_warnings=warnings[:10],
        validation_warning_count=len(warnings),
    )
    (TOOLS / "_build" / "usdz_proof.json").write_text(json.dumps(proof, indent=1), encoding="utf-8")
    print(json.dumps(proof, indent=1))
    ok = proof["shell_byte_identical"] and proof["shell_points_identical"] and aligned and stored and first == "kitchen-design.usda" \
        and proof["kitchen_meshes"] > 0 and proof["shell_meshes"] > 0 and not errors and not failed
    print("USDZ OK" if ok else "USDZ PROBLEM")
    return ok


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "package":
        sys.exit(0 if step2_package() else 1)
    step1_blender()
    sys.exit(subprocess.call([sys.executable, __file__, "package"]))
