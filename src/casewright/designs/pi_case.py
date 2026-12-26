"""Two-part snap case for a bare Raspberry Pi 5. Base and lid, no screws, no supports.
The board sits on four posts with pins through its mounting holes; the lid's posts hold it down."""
from types import SimpleNamespace

from manifold3d import Manifold

from ..checks import Result
from ..design import Design
from ..features import bead_x, bead_y, kami_flower, slots_x
from ..geom import box, overlap, rrect, slab, union
from ..parts.raspberry_pi_5 import PART as PI5
from ..stack import Stack

EDGE = [(0.0, 3.0), (0.10, 2.22), (0.40, 1.50), (0.88, 0.88), (1.50, 0.40), (2.20, 0.0)]   # (inset, depth) round-over


class PiCase(Design):
    key = "pi5-case"
    title = "Pi 5 case"
    summary = "Pocketable two-part case for a bare Raspberry Pi 5: every port open, vents on top and on both long sides."
    stack = Stack(PI5)
    material = "ASA or PETG, 0.4 mm nozzle, 0.2 mm layers, 6 walls, 40% gyroid infill"
    print_notes = "Lid prints top-down. Base prints as it sits."
    defaults = {"wall": 4.0, "mark": 12.0}   # mark: radius of the kami flower on the lid, 0 for none
    show_front, show_rear, show_exploded = (-62, 34), (118, 28), (-60, 20)

    def make(self):
        B = self.stack.board
        T, mark = self.params["wall"], self.params["mark"]
        zt = B.thickness
        f = B.feature
        XI0, XI1, YI0, YI1 = -0.6, B.size[0] + 0.5, -0.6, B.size[1] + 0.6
        XO0, XO1, YO0, YO1 = XI0 - T, XI1 + T, YI0 - T, YI1 + T
        ZF, ZB = -3.0, -5.4                    # floor top, underside
        ZC = self.stack.top + 2.0              # ceiling, level with the top of the jacks' opening
        ZT = ZC + 3.2                          # thicker than the round-over is deep, so there is a full edge over that opening
        ZP, TG, GAP, RO, RI = 1.0, 1.3, 0.25, 7.0, 2.0   # lap clearance: 0.15 printed as none

        def ring(inset, z):
            return [(x, y, z) for x, y in rrect(XO0 + inset, XO1 - inset, YO0 + inset, YO1 - inset, RO - inset).to_polygons()[0]]
        P = Manifold.hull_points(ring(1.2, ZB) + ring(0, ZB + 1.2) + [p for i, d in EDGE for p in ring(i, ZT - d)])
        def inner(z0, z1, off=0.0):
            return slab(XI0 - off, XI1 + off, YI0 - off, YI1 + off, RI + off, z0, z1)

        # openings. The lid's are open downward (lo = -2) so it can lift off past the connectors
        def openings(lo):
            cut = []
            zh = zt + 1.75
            # one opening for USB-C and both HDMI plugs, one for Ethernet and both USB stacks: posts between them snap off
            cut.append(box(f("usbc").at - 6.5, f("hdmi1").at + 6.0, YO0 - 1, 0.5, min(lo, zh - 4.1), zh + 4.1))
            cut.append(box(XI1 - 0.01, XO1 + 1, f("ethernet").at - 8.9, f("usb2").at + 7.6, lo, ZC))
            sd = f("microsd").at
            cut.append(box(XO0 - 1, XI0 + 0.01, sd - 7.5, sd + 7.5, ZB - 1, 0.9))
            cut.append(Manifold.cylinder(ZF - ZB + 2, 8.0, 8.0, 64).translate([XI0, sd, ZB - 1]))
            cut.append(box(XO0 - 1, XI0 + 0.01, 10.5, 25.5, min(lo, 0.9), 4.9))            # power button and LED
            return union(cut)

        # base
        base = (P ^ box(-99, 199, -99, 199, -99, ZP)) - inner(ZF, 99)
        base -= inner(-1.8, ZP + 0.01, TG + GAP) - inner(-1.9, ZP + 0.1)
        zb = -0.55
        g = dict(height=0.65, proud=0.55)
        base -= union([bead_y(XI0 - TG - GAP, -1, zb, 30, 52, **g), bead_y(XI1 + TG + GAP, 1, zb, 2, 54, **g),
                       bead_x(YI1 + TG + GAP, 1, zb, 10, 75, **g), bead_x(YI0 - TG - GAP, -1, zb, 50, 80, **g)])
        posts = [Manifold.cylinder(-ZF + 0.1, 3.0, 3.0, 40).translate([x, y, ZF - 0.1]) for x, y in B.holes]
        pins = [Manifold.cylinder(zt + 1.0, 1.15, 1.0, 32).translate([x, y, -0.01]) for x, y in B.holes]
        base = union([base - openings(ZP)] + posts + pins)

        # lid
        lid = (P ^ box(-99, 199, -99, 199, ZP, 99)) - inner(-9, ZC)
        tongue = inner(-1.5, ZP + 0.01, TG) - inner(-9, 99)
        # short beads, 0.12 over the gap: long ones would not close
        beads = [bead_y(XI0 - TG, -1, zb, 40, 48, proud=0.37)]
        beads += [bead_x(y, out, zb, x, x + 12, proud=0.37) for y, out, xs in ((YI1 + TG, 1, (14, 59)), (YI0 - TG, -1, (52, 68))) for x in xs]
        lid = union([lid, tongue] + beads)
        vents = slots_x(12, 5.5, 12, 2.4, YI1 - 0.01, YO1 + 1, 8.0, 15.0) + slots_x(52, 5.5, 6, 2.4, YO0 - 1, YI0 + 0.01, 10.5, 15.5)
        vents += slots_x(13, 5.5, 8, 2.4, 11, 45, ZC - 1, ZT + 1)          # over the processor
        lid -= union([openings(-2.0)] + vents)
        if mark:
            lid -= kami_flower(70.0, 28.0, mark).extrude(0.6).translate([0, 0, ZT - 0.5])
        holds = [(Manifold.cylinder(ZC - zt - 0.2 + 0.1, 2.6, 2.6, 40) - Manifold.cylinder(1.6, 1.5, 1.5, 32).translate([0, 0, -0.01])).translate([x, y, zt + 0.2])
                 for x, y in B.holes]
        lid = union([lid] + holds)
        self.s = SimpleNamespace(ZT=ZT, ZB=ZB, size=(XO1 - XO0, YO1 - YO0, ZT - ZB))
        return {"lid": lid, "base": base}

    def print_pose(self, name, m):
        return m.rotate([180, 0, 0]) if name == "lid" else m

    def checks(self):
        P, H = self.parts(), self.stack.solids()
        zt = self.stack.board.thickness
        hw = union(list(H.values())) + P["base"]
        far = max(overlap(P["lid"].translate([0, 0, dz]), hw) for dz in [2.0 + 0.5 * k for k in range(50)])
        under = (P["base"] ^ box(0, 85, 0, 56, -0.05, 0)).volume() / 0.05
        over = (P["lid"] ^ box(0, 85, 0, 56, zt + 0.2, zt + 0.25)).volume() / 0.05
        return [Result("Lid slides straight on", far < 1e-3, f"{far:.2f} mm3 of contact before the last 2 mm"),
                Result("Posts under the board", under > 60, f"{under:.0f} mm2"),
                Result("Lid posts hold the board down", over > 30, f"{over:.0f} mm2, 0.2 mm above the board")]
