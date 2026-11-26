"""Split every shell mesh into connected parts and print the bounding box of each (read-only).
Prints glTF coords (x, y-up, z). Plan coords used in the design: X = x, Y = -z (Blender frame)."""
import sys
import numpy as np
import trimesh

path = sys.argv[1]
filt = sys.argv[2:] if len(sys.argv) > 2 else None
scene = trimesh.load(path, force="scene")
for node_name in sorted(scene.graph.nodes_geometry):
    if filt and node_name not in filt:
        continue
    T, gname = scene.graph[node_name]
    mesh = scene.geometry[gname].copy()
    mesh.apply_transform(T)
    mesh.merge_vertices(merge_tex=True, merge_norm=True)
    parts = mesh.split(only_watertight=False)
    print(f"\n### {node_name}: {len(parts)} parts")
    out = []
    for p in parts:
        lo, hi = p.bounds
        out.append((lo, hi, len(p.faces)))
    out.sort(key=lambda r: (round(r[0][0], 2), round(r[0][2], 2), r[0][1]))
    for lo, hi, nf in out:
        sz = hi - lo
        # plan coords X=x, Y=-z
        print(f"  X {lo[0]:7.3f}..{hi[0]:7.3f}  Y {-hi[2]:7.3f}..{-lo[2]:7.3f}  Z {lo[1]:6.3f}..{hi[1]:6.3f}   size {sz[0]:.3f} x {sz[2]:.3f} x {sz[1]:.3f}  f={nf}")
