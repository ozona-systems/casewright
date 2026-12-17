"""Case features that designs share. Each returns a solid to add to, or cut from, a part."""
import math

from manifold3d import CrossSection, Manifold

from .geom import box, prism_x, prism_y


def eased_opening(xface, out, y0, y1, z0, z1, c=0.9):
    """45-degree eased rim for an opening in a wall at x = xface.
    out is +1 when the outside of the wall faces +x, -1 when it faces -x. Cut it from the wall."""
    xo, xi = xface + out * 0.02, xface - out * c
    return Manifold.hull_points(
        [(xo, y, z) for y in (y0 - c, y1 + c) for z in (z0 - c, z1 + c)] + [(xi, y, z) for y in (y0, y1) for z in (z0, z1)]
    )


def window_bevel(x0, x1, y0, y1, z_top, c=1.0):
    """Chamfer around a window in a face at z = z_top. Cut it from the face."""
    return Manifold.hull_points(
        [(x0, y0, z_top - c), (x1, y0, z_top - c), (x1, y1, z_top - c), (x0, y1, z_top - c)]
        + [(x0 - c, y0 - c, z_top + 0.01), (x1 + c, y0 - c, z_top + 0.01), (x1 + c, y1 + c, z_top + 0.01), (x0 - c, y1 + c, z_top + 0.01)]
    )


def slots_x(x_first, pitch, count, width, y0, y1, z0, z1):
    """A row of vent slots spaced along x. Cut them from a wall or floor."""
    return [box(x_first + pitch * k - width / 2, x_first + pitch * k + width / 2, y0, y1, z0, z1) for k in range(count)]


def bead_x(y_face, out, z, x0, x1, height=0.5, proud=0.38):
    """Snap bead running along x on a face at y = y_face (out = +1 when the face looks toward +y).
    Use a slightly taller, deeper one as the matching groove."""
    return prism_x([(y_face - out * 0.05, z - height), (y_face + out * proud, z), (y_face - out * 0.05, z + height)], x0, x1)


def bead_y(x_face, out, z, y0, y1, height=0.5, proud=0.38):
    """Snap bead running along y on a face at x = x_face (out = +1 when the face looks toward +x)."""
    return prism_y([(x_face - out * 0.05, z - height), (x_face + out * proud, z), (x_face - out * 0.05, z + height)], y0, y1)


def kami_flower(cx, cy, radius):
    """The kami flower, Ozona's mark, as a cross-section: an outer ring, six petal rings and a centre ring.
    Line width is the mark's own (radius x 18 / 340). Extrude it and cut 0.5 mm deep to deboss."""
    s, r = radius * 18 / 340, radius / 2

    def ring(x, y, rr):
        return (CrossSection.circle(rr + s / 2, 96) - CrossSection.circle(rr - s / 2, 96)).translate([x, y])

    m = ring(cx, cy, radius) + ring(cx, cy, r)
    for k in range(6):
        m += ring(cx + r * math.cos(k * math.pi / 3), cy + r * math.sin(k * math.pi / 3), r)
    return m
