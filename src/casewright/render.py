"""Draw a design as labelled PNGs without a GPU or a CAD program. Needs pillow (pip install casewright[render])."""
import os

import numpy as np

PLASTIC = [(214, 196, 160), (226, 210, 176), (196, 178, 142), (204, 186, 150)]
HARDWARE = {"board": (46, 125, 70), "hat": (40, 40, 44), "hat_panel": (22, 26, 34), "hat_flex": (200, 150, 60),
            "gpio": (40, 40, 44), "standoffs": (70, 70, 74), "microsd": (120, 60, 60), "power": (230, 230, 230)}
METAL = (176, 180, 186)
PAPER = (244, 241, 234)


def _tris(m, pose):
    me = m.to_mesh()
    v = np.asarray(me.vert_properties)[:, :3].astype(float) @ np.asarray(pose, float).T
    return v[np.asarray(me.tri_verts)]


def _camera(az, el):
    az, el = np.radians(az), np.radians(el)
    f = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    r = np.cross([0, 0, 1], f); r /= np.linalg.norm(r)
    return np.stack([r, np.cross(f, r), f])


def draw(items, az, el, width=1100, height=900, margin=60):
    """items: [(triangles (n, 3, 3), rgb)]. Returns a PIL image, flat-shaded with outlines."""
    from PIL import Image

    M = _camera(az, el)
    pts = np.concatenate([t.reshape(-1, 3) for t, _ in items]) @ M.T
    lo, hi = pts.min(0), pts.max(0)
    s = min((width - 2 * margin) / (hi[0] - lo[0]), (height - 2 * margin) / (hi[1] - lo[1]))
    ox, oy = (width - s * (hi[0] - lo[0])) / 2, (height - s * (hi[1] - lo[1])) / 2
    img = np.zeros((height, width, 3), np.float32); img[:] = PAPER
    depth = np.full((height, width), -1e9, np.float32)
    light = np.array([0.35, 0.45, 0.82]); light /= np.linalg.norm(light)
    for T, col in items:
        P = T @ M.T
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-9
        n[ok] /= ln[ok, None]
        shade = 0.42 + 0.58 * np.clip(np.abs(n @ (M @ light)), 0, 1)
        X = (P[..., 0] - lo[0]) * s + ox; Y = height - ((P[..., 1] - lo[1]) * s + oy); Z = P[..., 2]
        for i in np.where(ok)[0]:
            x, y, z = X[i], Y[i], Z[i]
            x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), width - 1))
            y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), height - 1))
            if x1 < x0 or y1 < y0:
                continue
            d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(d) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
            b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
            c = 1 - a - b
            zz = a * z[0] + b * z[1] + c * z[2]
            sub = depth[y0:y1 + 1, x0:x1 + 1]
            hit = (a >= -1e-4) & (b >= -1e-4) & (c >= -1e-4) & (zz > sub)
            sub[hit] = zz[hit]
            img[y0:y1 + 1, x0:x1 + 1][hit] = np.array(col) * shade[i]
    edge = (np.abs(np.diff(depth, axis=1, prepend=depth[:, :1])) > 0.6) | (np.abs(np.diff(depth, axis=0, prepend=depth[:1])) > 0.6)
    img[edge] *= 0.45
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def _label(im, text):
    from PIL import ImageDraw, ImageFont

    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)
    except OSError:
        f = ImageFont.load_default(26)
    d.rectangle([0, 0, im.width, 46], fill=(30, 30, 30)); d.text((16, 9), text, fill=(255, 255, 255), font=f)
    return im


def views(design, out, size=(1100, 900)):
    """Front, rear and exploded views, and one part alone when the design sets show_inside. Returns the files written."""
    os.makedirs(out, exist_ok=True)
    pose = getattr(design, "show_pose", np.eye(3))
    parts = design.parts()
    hw = design.stack.solids() if design.stack else {}
    def scene(lift=0.0, pose=pose):
        names = list(parts)
        it = [(_tris(m.translate([0, 0, lift * (i - (len(names) - 1) / 2) * 2]), pose), PLASTIC[i % len(PLASTIC)]) for i, (n, m) in enumerate(reversed(list(parts.items())))]
        return it + [(_tris(m, pose), HARDWARE.get(n, METAL)) for n, m in hw.items()]
    shots = (("front", scene(), design.show_front), ("rear", scene(pose=getattr(design, "show_rear_pose", pose)), design.show_rear), ("exploded", scene(36.0), design.show_exploded))
    if hasattr(design, "show_inside"):
        part, angle = design.show_inside
        shots += (("inside", [(_tris(parts[part], pose), PLASTIC[0])], angle),)
    files = []
    for name, items, (az, el) in shots:
        p = os.path.join(out, f"{design.key}_{name}.png")
        _label(draw(items, az, el, *size), f"{design.title} - {name}").save(p); files.append(p)
    return files


if __name__ == "__main__":      # python -m casewright.render OUT: every design, for the docs
    import sys

    from . import registry

    for key in sorted(registry.designs()):
        print("\n".join(views(registry.design(key), sys.argv[1])))
