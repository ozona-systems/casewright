"""Checks every design goes through before its files are worth printing."""
from dataclasses import asdict, dataclass

import numpy as np

from .geom import overlap, to_trimesh, union


@dataclass
class Result:
    name: str
    ok: bool
    detail: str = ""

    def as_dict(self):
        return asdict(self)


def run(design):
    """Run the standard checks, then the design's own. Returns a list of Result."""
    parts, stack = design.parts(), design.stack
    out = []
    for n, m in parts.items():
        t = to_trimesh(m)
        bodies = len(m.decompose())
        out.append(Result(f"{n}: one watertight solid", bool(t.is_watertight) and bodies == 1, f"{bodies} body, {m.volume() / 1000:.1f} cm3"))
    names = list(parts)
    worst = max([overlap(parts[a], parts[b]) for i, a in enumerate(names) for b in names[i + 1:]] or [0.0])
    out.append(Result("Parts do not overlap each other", worst < 1e-3, f"{worst:.3f} mm3"))
    if stack is not None:
        for label, tallest in (("Clears the hardware", False), ("Clears the hardware at the tallest stack", True)):
            hw = stack.solids(tallest)
            bad = [f"{pn}/{hn} {overlap(pm, hm):.2f}" for pn, pm in parts.items() for hn, hm in hw.items() if overlap(pm, hm) > 1e-3]
            out.append(Result(label, not bad, ", ".join(bad) or "no contact"))
        whole = union(list(parts.values()))
        for label, c in stack.corridors().items():
            v = overlap(whole, c)
            out.append(Result(f"Open: {label}", v < 1e-6, "clear" if v < 1e-6 else f"blocked by {v:.2f} mm3"))
    for n, m in design.printable().items():
        out.append(_printability(n, to_trimesh(m)))
    out.extend(design.checks())
    return out


def _printability(name, t):
    n, a, zc = t.face_normals, t.area_faces, t.triangles_center[:, 2]
    bed = a[(n[:, 2] < -0.985) & (zc <= 0.05)].sum()
    ceil = a[(n[:, 2] < -0.985) & (zc > 0.05)].sum()
    steep = a[(n[:, 2] < -0.72) & (n[:, 2] >= -0.985) & (zc > 0.05)].sum()
    return Result(f"{name}: sits on the bed", bed > 100,
                  f"bed contact {bed:.0f} mm2, bridged ceilings {ceil:.0f} mm2, slopes past 45 degrees {steep:.0f} mm2, height {t.bounds[1][2]:.1f} mm")


def sharp_edges(design, angle=80.0):
    """Length of outside edges sharper than `angle` degrees: the ones a hand would feel. mm."""
    import trimesh

    m = to_trimesh(union(list(design.parts().values())))
    ang = np.degrees(m.face_adjacency_angles)
    ev = m.vertices[m.face_adjacency_edges]
    mid, ln = ev.mean(1), np.linalg.norm(ev[:, 0] - ev[:, 1], axis=1)
    d = np.abs(trimesh.proximity.signed_distance(m.convex_hull, mid))
    return float(ln[m.face_adjacency_convex & (d < 0.25) & (ln > 0.3) & (ang > angle)].sum())
