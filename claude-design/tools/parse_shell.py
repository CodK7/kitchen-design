"""List every node/mesh in base-shell.glb with its world bounding box (read-only)."""
import sys, json
import numpy as np
import trimesh
from pygltflib import GLTF2

path = sys.argv[1]
g = GLTF2().load(path)
print("asset:", g.asset)
print("scenes:", len(g.scenes), "nodes:", len(g.nodes), "meshes:", len(g.meshes), "materials:", len(g.materials))
for i, m in enumerate(g.materials):
    pbr = m.pbrMetallicRoughness
    print(f"  mat[{i}] {m.name} base={pbr.baseColorFactor if pbr else None} alpha={m.alphaMode}")
print("extras on scene:", g.scenes[0].extras if g.scenes else None)

scene = trimesh.load(path, force="scene")
print("\nscene bounds:", scene.bounds)
rows = []
for node_name in scene.graph.nodes_geometry:
    T, geom_name = scene.graph[node_name]
    mesh = scene.geometry[geom_name]
    b = trimesh.transform_points(mesh.bounds_corners if hasattr(mesh,'bounds_corners') else trimesh.bounds.corners(mesh.bounds), T)
    lo, hi = b.min(0), b.max(0)
    rows.append((node_name, geom_name, lo, hi, len(mesh.faces)))
rows.sort(key=lambda r: r[0])
for n, gname, lo, hi, nf in rows:
    print(f"{n:45s} lo=({lo[0]:7.3f},{lo[1]:7.3f},{lo[2]:7.3f}) hi=({hi[0]:7.3f},{hi[1]:7.3f},{hi[2]:7.3f}) faces={nf}")
