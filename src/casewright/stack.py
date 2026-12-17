"""A stack is the hardware a case is built around: a board, usually with a hat mounted over it on standoffs.
Everything is expressed in the board's frame."""
from dataclasses import dataclass

from manifold3d import Manifold

from .geom import box, slab, union
from .parts.base import Part


@dataclass(frozen=True)
class Stack:
    board: Part
    hat: Part | None = None      # leave out for a bare board
    gap: float = 0.0             # top of the board to the underside of the hat's PCB (standoff length)
    gap_tolerance: float = 0.8   # how much taller the stack may come out; cases must fit both
    standoff_d: float = 5.8
    screw_head: tuple = (5.0, 1.9)   # diameter, height under the board
    unverified: tuple = ()

    @property
    def offset(self):
        """Where the hat's corner sits in the board's frame, from lining up the mounting holes."""
        if self.hat is None:
            return (0.0, 0.0)
        (bx, by), (hx, hy) = min(self.board.holes), min(self.hat.holes)
        return (bx - hx, by - hy)

    @property
    def hat_rect(self):
        ox, oy = self.offset
        return (ox, ox + self.hat.size[0], oy, oy + self.hat.size[1])

    @property
    def active(self):
        ox, oy = self.offset
        a = self.hat.active
        return (ox + a[0], ox + a[1], oy + a[2], oy + a[3])

    @property
    def hat_z(self):
        return self.board.thickness + self.gap

    @property
    def top(self):
        """Board underside to the hat's top face (the glass, for a display)."""
        if self.hat is None:
            return self.board.thickness + max([f.body[5] - self.board.thickness for f in self.board.features if f.body] or [0.0])
        return self.hat_z + self.hat.thickness

    @property
    def top_max(self):
        return self.top + self.gap_tolerance

    def solids(self, tallest=False):
        """The hardware as solids, for interference checks and renders."""
        b, h = self.board, self.hat
        gap = self.gap + (self.gap_tolerance if tallest else 0.0)
        zt, zh = b.thickness, b.thickness + gap
        ox, oy = self.offset
        p = {"board": slab(0, b.size[0], 0, b.size[1], b.corner_radius, 0, zt)
             - union([Manifold.cylinder(zt + 2, b.hole_d / 2, b.hole_d / 2, 32).translate([x, y, -1]) for x, y in b.holes])}
        for f in b.features:
            if f.body:
                x0, x1, y0, y1, z0, z1 = f.body
                p[f.name] = box(x0, x1, y0, y1, z0, zh if (h and f.name == "gpio") else z1)
        if h is None:
            return p
        r, (hd, hh) = self.standoff_d / 2, self.screw_head
        p["standoffs"] = union(
            [Manifold.cylinder(gap, r, r, 24).translate([x, y, zt]) for x, y in b.holes]
            + [Manifold.cylinder(hh, hd / 2, hd / 2, 24).translate([x, y, -hh]) for x, y in b.holes]
        )
        p["hat"] = slab(ox, ox + h.size[0], oy, oy + h.size[1], h.corner_radius, zh, zh + (h.pcb_thickness or h.thickness))
        for f in h.features:
            if f.body:
                x0, x1, y0, y1, z0, z1 = f.body
                p["hat_" + f.name] = box(ox + x0, ox + x1, oy + y0, oy + y1, zh + z0, zh + z1)
        return p

    def corridors(self):
        """Spaces a case must leave completely open, keyed by what they are for."""
        c = {f.label or f.name: box(*f.access) for f in self.board.features if f.access}
        if self.hat and self.hat.active:
            x0, x1, y0, y1 = self.active
            c["Screen lit area"] = box(x0, x1, y0, y1, self.top, self.top + 40)
        return c

    def describe(self):
        return {
            "board": self.board.key, "hat": self.hat.key if self.hat else None, "gap": self.gap, "gap_tolerance": self.gap_tolerance,
            "height": self.top, "hat_offset": list(self.offset),
            "unverified": list(self.unverified) + list(self.board.unverified) + list(self.hat.unverified if self.hat else ()),
        }
