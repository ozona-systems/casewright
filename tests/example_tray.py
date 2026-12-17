"""The worked example from docs/adding-a-design.md: a drop-in tray for a bare Raspberry Pi 5."""
from manifold3d import Manifold

from casewright import Design, Stack
from casewright.geom import slab, union
from casewright.parts.raspberry_pi_5 import PART as PI5


class Tray(Design):
    key = "tray"
    title = "Tray"
    summary = "Open tray: a floor, a low rim and a post under each mounting hole."
    stack = Stack(PI5)
    defaults = {"wall": 2.0, "clearance": 0.4, "lift": 3.0}

    def make(self):
        wall, c, lift = (self.params[k] for k in ("wall", "clearance", "lift"))
        x, y = self.stack.board.size
        r = self.stack.board.corner_radius + c
        tray = slab(-c - wall, x + c + wall, -c - wall, y + c + wall, r + wall, -lift - wall, 1.2)
        tray -= slab(-c, x + c, -c, y + c, r, -lift, 5)
        posts = [Manifold.cylinder(lift + 0.1, 3.0, 3.0, 32).translate([hx, hy, -lift - 0.1]) for hx, hy in self.stack.board.holes]
        tray = union([tray] + posts)
        return {"tray": tray - union(self.stack.corridors().values())}   # open the rim wherever a plug or card goes
