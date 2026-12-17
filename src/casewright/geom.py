"""Solid-modelling helpers on top of manifold3d. All units are millimetres."""
import numpy as np
from manifold3d import CrossSection, JoinType, Manifold, OpType

Box = tuple  # (x0, x1, y0, y1, z0, z1)


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rrect(x0, x1, y0, y1, r):
    """Rounded rectangle cross-section."""
    cs = CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r])
    return cs.offset(r, JoinType.Round, 2.0, 48)


def slab(x0, x1, y0, y1, r, z0, z1):
    """Rounded rectangle extruded from z0 to z1."""
    return rrect(x0, x1, y0, y1, r).extrude(z1 - z0).translate([0, 0, z0])


def ccw(pts):
    """Polygon points in counter-clockwise order (manifold3d drops clockwise outlines)."""
    p = [(float(a), float(b)) for a, b in pts]
    area = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    return p if area > 0 else p[::-1]


def prism_x(pts_yz, x0, x1):
    """Extrude a (y, z) polygon along x."""
    m = CrossSection([ccw(pts_yz)]).extrude(x1 - x0)
    return m.transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def prism_y(pts_xz, y0, y1):
    """Extrude an (x, z) polygon along y."""
    m = CrossSection([ccw(pts_xz)]).extrude(y1 - y0)
    return m.transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])


def prism_z(pts_xy, z0, z1):
    """Extrude an (x, y) polygon along z."""
    return CrossSection([ccw(pts_xy)]).extrude(z1 - z0).translate([0, 0, z0])


def union(parts):
    return Manifold.batch_boolean(list(parts), OpType.Add)


def overlap(a, b):
    """Volume two solids share, mm3."""
    return (a ^ b).volume()


def to_trimesh(m):
    import trimesh

    me = m.to_mesh()
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=True)


def on_bed(m):
    """Move a solid so its bounding box starts at the origin."""
    b = m.bounding_box()
    return m.translate([-b[0], -b[1], -b[2]])
