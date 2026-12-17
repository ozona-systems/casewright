"""Write print files: one STL per part and a 3MF build plate that opens directly in a slicer."""
import os

import numpy as np

from .geom import to_trimesh


def write(design, out, copies=1, bed=256.0, gap=6.0, stl=True):
    """Returns {"plate": path, "stl": [paths], "plate_size": (x, y), "fits_bed": bool}."""
    import trimesh

    os.makedirs(out, exist_ok=True)
    meshes = {n: to_trimesh(m) for n, m in design.printable().items()}
    for n, t in meshes.items():
        if not t.is_watertight:
            raise ValueError(f"{design.key}/{n} is not watertight")
    files = []
    if stl:
        for n, t in meshes.items():
            p = os.path.join(out, f"{design.key}_{n}.stl"); t.export(p); files.append(p)
    placed, x, y, h = [], 0.0, 0.0, 0.0
    for n, mesh in meshes.items():
        for i in range(copies):
            t = mesh.copy()
            if x and x + t.extents[0] > bed - 2 * gap:          # next row
                x, y, h = 0.0, y + h + gap, 0.0
            t.apply_translation([x - t.bounds[0][0], y - t.bounds[0][1], -t.bounds[0][2]])
            placed.append((f"{design.key}_{n}" + (f"_{i + 1}" if copies > 1 else ""), t))
            x, h = t.bounds[1][0] + gap, max(h, t.extents[1])
    b = np.array([t.bounds for _, t in placed]); lo, hi = b[:, 0].min(0), b[:, 1].max(0)
    scene = trimesh.Scene()
    for label, t in placed:
        t.apply_translation([bed / 2 - (lo[0] + hi[0]) / 2, bed / 2 - (lo[1] + hi[1]) / 2, 0])
        scene.add_geometry(t, node_name=label, geom_name=label)
    plate = os.path.join(out, f"{design.key}" + (f"_x{copies}" if copies > 1 else "") + ".3mf")
    scene.export(plate)
    back = trimesh.load(plate)
    if len(back.geometry) != len(placed) or not all(g.is_watertight for g in back.geometry.values()):
        raise ValueError(f"{plate} did not read back cleanly")
    size = (float(hi[0] - lo[0]), float(hi[1] - lo[1]))
    return {"plate": plate, "stl": files, "plate_size": size, "fits_bed": max(size) <= bed, "objects": len(placed)}
