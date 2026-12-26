"""Two-half snap shell for a Raspberry Pi-footprint board under a square display hat.

One body, two designs: HomePod leans back on a foot (desk or bedside), Slab lies flat or is carried.
Front half prints face-down, rear half prints standing; no screws.

Frame: the board's (x along the long edge from the card end, y from the USB-C/HDMI edge to the
header edge, z = 0 under the board, +z toward the screen)."""
from types import SimpleNamespace

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

from ..checks import Result
from ..design import Design
from ..features import eased_opening as ease
from ..features import kami_flower, window_bevel
from ..geom import box, ccw, overlap, prism_x, prism_y, rrect, slab, to_trimesh, union
from ..parts.hyperpixel4_square import PART as HYPERPIXEL4_SQUARE
from ..parts.raspberry_pi_5 import PART as PI5
from ..stack import Stack

# Standoffs and header extender supplied with the display. 16.0 is measured from photos, not published.
PI5_HYPERPIXEL = Stack(PI5, HYPERPIXEL4_SQUARE, gap=16.0, gap_tolerance=0.8,
                       unverified=("Standoff length 16.0 (stack height 22.0): check with calipers before printing.",))


def shell(stack, flat=False, wall=4.0, frame=8.5, lean=12.0, foot_reach=18.0, mark=0.0):
    """Build the shell. Returns everything it computed; .front() and .rear() make the two halves."""
    B = stack.board
    PCB_T = B.thickness
    USBC_X, HDMI0_X, HDMI1_X = (B.feature(n).at for n in ("usbc", "hdmi0", "hdmi1"))
    ETH_Y, USB3_Y, USB2_Y = (B.feature(n).at for n in ("ethernet", "usb3", "usb2"))
    HP_X0, HP_X1, HP_Y0, HP_Y1 = stack.hat_rect
    STACK, STACK_MAX = stack.top, stack.top_max
    TG, GAP = 1.3, 0.25                       # tongue thickness, lap clearance (0.15 printed as none)
    SLIDE = 0.7                               # the front half slides on past the hat's edges with this much room
    XI0, XI1 = min(-0.6, HP_X0 - SLIDE), B.size[0] + 0.5          # inner cavity
    YI0, YI1 = HP_Y0 - 2.0, max(B.size[1] + 3.1, HP_Y1 + SLIDE - 0.1)
    HW1 = -0.5
    GUIDE = 0.4                               # room between the display's edges and the ribs that guide it
    Z_GUIDE = stack.hat_z - 0.6               # the guides start just under the display
    STOP = 0.2                                # room between the board's ends and the stops that locate it
    Z_LIP = STACK_MAX + 0.3                   # underside of the front lip
    Z_TOP = Z_LIP + 2.0             # the bezel over the glass: ten layers, not six
    FLAT = flat
    T = wall
    XO0, XO1, YO0, YO1 = XI0 - T, XI1 + T, YI0 - T, YI1 + T
    WALL_R = 3.4              # rear wall
    FRAME = frame             # plastic frame width around the screen
    ACT = stack.active
    WIN_Y1 = ACT[3] + 1.5     # keep 1.5 mm clear below the lit area
    WIN = (XO0 + FRAME, XO1 - FRAME, YO0 + FRAME, WIN_Y1)
    if FLAT: YO1 = WIN_Y1 + FRAME   # slab: same frame width along the bottom too
    LEAN = 0.0 if FLAT else lean
    th = np.radians(LEAN); sn, cs = np.sin(th), np.cos(th)
    ZP = 1.0                  # parting plane on the sides and base
    RO, RI = 7.0, 3.0         # outer / inner corner radii
    ZPI = -3.6 - WALL_R                # rear face behind the Pi (pod z): 3.6 mm of air under the board
    ZTOPBACK = 7.8            # rear face behind the top of the screen
    SH0, SH1 = 2.5, -16.0     # shoulder runs between these pod-y values
    FOOT_E, FOOT_H = (0.0 if FLAT else foot_reach), 17.0
    TOE = 4.5                 # the foot's rear edge is this thick, not a feather edge
    EDGE = [(0.0, 3.0), (0.10, 2.22), (0.40, 1.50), (0.88, 0.88), (1.50, 0.40), (2.20, 0.0)]   # (inset, depth) round-over profile
    R_TOP = 3.0               # round-over where the top end meets the back
    RR = 9.0                  # rear corner radius
    U_D = -cs * (YO1 if FLAT else YI1 + T) + sn * ZPI                   # desk plane (world height)
    def w(y, z): return (sn * y + cs * z, -cs * y + sn * z)          # pod (y,z) -> world (depth, height)
    JACKS = (ETH_Y - 8.9, USB2_Y + 7.6)                  # one opening for Ethernet and both USB stacks, 1 mm clear each side (0.4 held the halves apart in print)
    JACK_Z = PCB_T + 16.0 + 2.0                          # 2 mm over the jacks' tops: a board sitting high must not land the wall on them
    # The shoulder and upper back are thickened on the inside, up to FIN_Z (just under the display's flex). The rear half
    # prints standing, so the added plastic hangs from the shell: it grows from nothing at FIN_Y at FIN_K (52 degrees), no faster.
    RIB_Y = -10.0             # above here (toward the top) the thickening is ribs, below it is solid
    FIN_Y, FIN_Z, FIN_K = HW1 - 0.7, 13.8, 1.3   # 3.7 behind the display for its flex and touch controller, wherever they sit
    def zprof(y):                                        # rear outer surface (without the foot), pod z at pod y
        if y >= SH0: return ZPI
        if y <= SH1:
            d = min(max(YO0 + R_TOP - y, 0.0), R_TOP)
            return ZTOPBACK + R_TOP - (R_TOP ** 2 - d ** 2) ** 0.5
        t = (SH0 - y) / (SH0 - SH1); return ZPI + (ZTOPBACK - ZPI) * (3 * t * t - 2 * t ** 3)
    def ydesk(z): return (sn * z - U_D) / cs
    W2P = [[1, 0, 0, 0], [0, sn, -cs, 0], [0, cs, sn, 0]]   # world -> pod
    P2W = [[1, 0, 0, 0], [0, sn, cs, 0], [0, -cs, sn, 0]]   # pod -> world (print/standing pose)
    COIN = (36.0, 48.0)       # coin slot along the base seam (slab only)
    MARK_XY = (67.0, 30.0)    # centre of the mark on the rear face
    TABS = ((3.0, 9.5), (39.0, 49.0))   # rear-half wall tabs that carry the card-edge hooks

    def loft(inset=0.0, foot=True, flatback=False):
        """body that follows the hardware: sections stacked up the pod, rear corners rounded at every height"""
        ys = [YI1 + 30 - 0.5 * k for k in range(0, 400) if YI1 + 30 - 0.5 * k > YO0 - 0.01]
        secs = []
        for y in ys:
            Y, Z = w(y, ZPI if flatback else zprof(y))
            if foot and Z < U_D + FOOT_H:
                t = max((Z - U_D - TOE) / (FOOT_H - TOE), 0.0); Y -= FOOT_E * (1 - t) ** 2      # blunt toe, then a curve up into the body
            if FLAT and inset == 0:
                Y += float(np.interp(Z - U_D, [0, 0.5, 1.0, 1.6, 2.3, 3.0], [1.9, 1.2, 0.75, 0.3, 0.07, 0.0]))
            secs.append((Z, Y + inset))
        r = RR if inset == 0 else 1.5
        def sec(Z, Y): return [(x, yy, Z) for (x, yy) in rrect(XO0 + inset, XO1 - inset, Y, Y + 140, r).to_polygons()[0]]
        parts = [Manifold.hull_points(sec(*a) + sec(*b)) for a, b in zip(secs[:-1], secs[1:])]
        return union(parts).transform(W2P) ^ Manifold.cube([400, 400, 400]).translate([-200, -200, U_D + (inset if inset else 0)]).transform(W2P)

    def eases():
        e = [ease(XO1, 1, JACKS[0], JACKS[1], 1.0, JACK_Z)]
        e.append(ease(XO0, -1, 12.2, 26.5, 1.0, 8.0))
        return e

    def slabI(z0, z1, off=0.0):
        return slab(XI0 - off, XI1 + off, YI0 - off, YI1 + off, RI + off, z0, z1)

    def outline(x0, x1, y0, y1, r, trunc):
        """rounded rectangle; with trunc the two corners at the y1 end finish on a 45-degree flat so that end prints cleanly on the bed"""
        pts = [(float(a), float(b)) for a, b in rrect(x0, x1, y0, y1, r).to_polygons()[0]]
        if not trunc: return pts
        k = r * (1 - np.sin(np.pi / 4))                     # where the arc reaches 45 degrees
        keep = [(a, b) for a, b in pts if not (b > y1 - r and (a < x0 + r or a > x1 - r) and (b - (y1 - r)) > r * np.sin(np.pi / 4) - 1e-6)]
        keep += [(x0 + k, y1 - k), (x0 + 2 * k, y1), (x1 - 2 * k, y1), (x1 - k, y1 - k)]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        return sorted(set(keep), key=lambda p: np.arctan2(p[1] - cy, p[0] - cx))

    def body(flatback=False):
        yb = YO1 if FLAT else 100
        pts = [(x, y, -60.0) for (x, y) in outline(XO0, XO1, YO0, yb, RO, FLAT)]
        for inset, depth in EDGE:                              # 3 mm round-over, finished so it still prints face-down
            pts += [(x, y, Z_TOP - depth) for (x, y) in outline(XO0 + inset, XO1 - inset, YO0 + inset, yb - inset, RO - inset, FLAT)]
        p = Manifold.hull_points(pts)
        return p ^ loft(flatback=flatback)

    def front():
        P = body()
        m = (P ^ box(-99, 199, -99, 199, ZP, 99)) + (P ^ box(-99, 199, -99, YI0, -99, ZP + 0.01))
        m += slabI(-1.5, ZP + 0.01, TG) ^ box(-99, 199, YI0 - 0.01, 199, -99, 99) ^ P  # tongue (sides + base)
        # snap beads on the tongue
        zb, h, p = -0.55, 0.5, 0.37                       # 0.12 over the gap, on four short beads: the first print's long beads at 0.23 would not close
        xl, xr, yb = XI0 - TG, XI1 + TG, YI1 + TG
        add = [prism_y([(xl + 0.05, zb - h), (xl - p, zb), (xl + 0.05, zb + h)], 50.5, 55),
               prism_y([(xl + 0.05, zb - h), (xl - p, zb), (xl + 0.05, zb + h)], 35.8, 38.6),
               prism_y([(xr - 0.05, zb - h), (xr + p, zb), (xr - 0.05, zb + h)], 0.5, 54),
               prism_x([(yb - 0.05, zb - h), (yb + p, zb), (yb - 0.05, zb + h)], 14, 26),
               prism_x([(yb - 0.05, zb - h), (yb + p, zb), (yb - 0.05, zb + h)], 59, 71)]
        m = union([m] + add) ^ (P + box(-99, 199, 0, 199, -3, 99))
        cut = [slabI(-60, Z_LIP), box(XI0 - 0.6, XI1, YI0, YI1 + 0.6, 12.0, Z_LIP)]
        x0, x1, y0, y1 = WIN
        cut.append(box(x0, x1, y0, y1, Z_LIP - 1, Z_TOP + 1))
        cut.append(window_bevel(x0, x1, y0, y1, Z_TOP))
        # USB / Ethernet notches, open at the parting line
        cut.append(box(XI1 - 0.01, XO1 + 1, JACKS[0], JACKS[1], -2, JACK_Z))
        # SD card + power button / LED
        cut.append(box(XO0 - 1, XI0 + 0.01, 12.2, 35.5, -2, ZP + 0.01))
        cut.append(box(XO0 - 1, XI0 + 0.01, 12.2, 26.5, ZP - 0.1, 8.0))
        for (y0, y1) in TABS:
            cut.append(box(XO0 - 1, XI0 + 0.01, y0 - 0.2, y1 + 2.8, -2, 3.8))
        # exhaust slots along the top
        for k in range(14):
            x = 8 + 5.5 * k
            cut.append(box(x - 1.2, x + 1.2, YO0 - 1, YI0 + 0.01, 11.5, 16.0))
        if FLAT:                                           # coin slot on the seam: a twist opens the case
            cut.append(box(COIN[0], COIN[1], YO1 - 2.0, YO1 + 1, ZP - 0.01, ZP + 0.8))
        m -= union(cut + eases())
        # guides around the display: eight short ribs leave GUIDE of room, so the glass sits square in the window
        def lead(lo, hi, d):                             # rib profile along the slide: a 45-degree lead-in, then full depth
            return [(lo, Z_GUIDE), (hi, Z_GUIDE + abs(hi - lo)), (hi, Z_LIP + 0.01), (lo, Z_LIP + 0.01)]
        guides = []
        for (y0, y1) in ((-18.0, -15.0), (37.0, 39.2)):
            guides.append(prism_y(lead(XI0 - 0.61, HP_X0 - GUIDE, 1), y0, y1))
            guides.append(prism_y(lead(XI1 + 0.01, HP_X1 + GUIDE, -1), y0, y1))
        for (x0, x1) in ((5.0, 8.0), (70.0, 73.0)):
            guides.append(prism_x(lead(YI0 - 0.01, HP_Y0 - GUIDE, 1), x0, x1))
            guides.append(prism_x(lead(YI1 + 0.61, HP_Y1 + GUIDE, -1), x0, x1))
        return union([m] + guides)

    def rear():
        P = body()
        ycross = next(y / 100 for y in range(int(SH0 * 100), int(SH1 * 100), -1) if zprof(y / 100) >= ZP)   # shoulder passes the parting line here
        shell = P - (loft(WALL_R, foot=False) ^ box(XI0, XI1, -99, YI1, -99, 99))
        m = shell ^ (box(-99, 199, YI0 + 0.15, 199, -99, ZP) + (slab(XI0 + 0.15, XI1 - 0.15, YI0 + 0.15, YI1, RI, ZP - 0.01, 99) ^ box(-99, 199, -99, FIN_Y, -99, 99)))   # was ycross + 0.3, which pared the shell to a feather edge where the slope crosses the seam
        cut = [slabI(-1.8, ZP + 0.01, TG + GAP) - slabI(-1.9, ZP + 0.1)]
        zb, h, d = -0.55, 0.65, 0.55
        gx0, gx1, gy1 = XI0 - TG - GAP, XI1 + TG + GAP, YI1 + TG + GAP
        cut += [prism_y([(gx0 + 0.05, zb - h), (gx0 - d, zb), (gx0 + 0.05, zb + h)], -22, 56),
                prism_y([(gx1 - 0.05, zb - h), (gx1 + d, zb), (gx1 - 0.05, zb + h)], -22, 56),
                prism_x([(gy1 - 0.05, zb - h), (gy1 + d, zb), (gy1 - 0.05, zb + h)], 10, 75)]
        # SD card notch with finger room, sloped top so it prints clean
        cut.append(prism_x([(12.5, ZP + 0.01), (35.5, ZP + 0.01), (35.5, -7.0), (20.5, -7.0)], XO0 - 1, XI0 + 0.01))
        # USB-C / HDMI plugs pass through the shoulder
        zc = PCB_T + 1.6
        zh = PCB_T + 1.75
        cut.append(box(USBC_X - 6.5, HDMI1_X + 6.0, -60, HW1, zh - 4.1, zh + 4.1))   # one opening for USB-C and both HDMI plugs
        # intake grille behind the Pi, exhaust slots behind the top of the screen
        for k in range(7 if mark else 11):               # the grille gives way to the mark
            x = 14 + 5.5 * k
            cut.append(box(x - 1.2, x + 1.2, 16, 44, -99, ZPI + WALL_R + 0.05))
        for k in range(9):
            x = 52 + 3.9 * k
            cut.append(box(x - 0.9, x + 0.9, -25.5, SH1 - 1.0, ZTOPBACK - 1, FIN_Z + 1.0))
        sdp = CrossSection([ccw([(12.5, ZP + 0.01), (35.5, ZP + 0.01), (35.5, -7.0), (20.5, -7.0)])])
        sd_ease = Manifold.hull_points([(XO0 - 0.02, y, z) for (y, z) in sdp.offset(0.9, JoinType.Miter, 4.0).to_polygons()[0]] +
                                       [(XO0 + 0.9, y, z) for (y, z) in sdp.to_polygons()[0]]) ^ box(-99, 199, -99, 199, -99, ZP)
        if FLAT:
            cut.append(box(COIN[0], COIN[1], YO1 - 2.0, YO1 + 1, ZP - 0.8, ZP + 0.01))
        if mark:
            cut.append(kami_flower(MARK_XY[0], MARK_XY[1], mark).extrude(0.6).translate([0, 0, ZPI - 0.1]))
        m -= union(cut + eases()[:1] + [sd_ease])
        inside = P ^ box(-99, 199, YI0 + 0.15, 199, -99, 99)
        add = []
        def col(pts):                                   # (x,y) outline extruded up to the board underside
            return CrossSection([ccw(pts)]).extrude(60).translate([0, 0, -60])
        for b in (col([(XI0, 37.5), (1.0, 37.5), (1.0, 49.0), (0.8, 49.2), (0.8, YI1 + 0.1), (XI0, YI1 + 0.1)]),
                  col([(XI0, 4.5), (1.0, 4.5), (1.0, 9.9), (XI0, 11.5)]),
                  box(8.0, 56.0, 55.2, YI1 + 0.1, -60, 0), box(64.5, 80.0, 55.2, YI1 + 0.1, -60, 0),
                  col([(84.0, 18.9), (XI1 + 0.1, 18.9), (XI1 + 0.1, 23.0), (84.0, 21.4)]),
                  col([(84.0, 36.8), (XI1 + 0.1, 36.8), (XI1 + 0.1, 40.9), (84.0, 39.3)])):
            add.append(b ^ inside)
        zc = PCB_T + 0.25
        for (x0, x1) in ((20.0, 26.0), (66.0, 72.0)):
            add.append(prism_x([(YI1 + 0.1, zc), (55.35, zc), (55.35, zc + 0.4), (YI1 + 0.1, zc + 0.4 + 3.75)], x0, x1))
            add.append(box(x0, x1, 56.45, YI1 + 0.1, -0.01, zc + 0.01))
        tabs = []
        for (y0, y1) in TABS:
            tabs.append(P ^ box(-99, XI0, -99, 199, -99, 99) ^ prism_x([(y0, -3.0), (y0, 3.6), (y1, 3.6), (y1 + 2.6, 1.0), (y1 + 2.6, -3.0)], -99, 99))
            tabs.append(box(XI0 - 0.05, -STOP, y0 + 1.7, y1 - 1.2, -3.0, zc + 1.45))          # stop: the board's card end butts this
            ov = 0.4 if y0 < 20 else 0.55
            tabs.append(prism_y([(-STOP - 0.05, zc), (ov, zc), (ov, zc + 0.4), (-STOP - 0.05, zc + 1.45)], y0 + 1.7, y1 - 1.2))
        for (y0, y1) in ((19.2, 21.2), (37.1, 39.1)):                 # stops: the board's USB end butts these
            add.append(box(B.size[0] + STOP, XI1 + 0.1, y0, y1, -0.01, PCB_T))
        feats = union(add) ^ (box(-999, 999, -999, 999, -99, -1.8) + slab(XI0 + 0.12, XI1 - 0.12, YI0, YI1 - 0.12, RI, -1.81, 99))
        feet = []
        if FLAT:                                           # four low feet so the rear grille can breathe when it lies on a desk
            for (fx, fy) in ((8, 6), (77, 6), (8, 52), (77, 52)):
                feet.append(Manifold.cylinder(1.6, 2.4, 4.0, 40).translate([fx, fy, ZPI - 1.6 + 0.0]).translate([0, 0, 0.01]))
        room = loft(WALL_R - 0.3, foot=False) ^ slab(XI0 + 0.15, XI1 - 0.15, YI0 + 0.15, YI1, RI, -99, 99)
        zi = zprof(FIN_Y) + WALL_R
        zu, yf = -1.0, SH0 + 0.1                         # it starts on the floor under the board's edge, 1 mm below the board
        prof = ccw([(yf, ZPI + WALL_R - 0.1), (yf - (zu - ZPI - WALL_R) / FIN_K, zu), (FIN_Y, zu), (FIN_Y - (FIN_Z - zu) / FIN_K, FIN_Z),
                    (YI0, FIN_Z), (YI0, -99), (yf, -99)])
        heads = [box(hx - 4.2, hx + 4.2, -0.4, 9, -2.4, 9) for (hx, hy) in B.holes if hy < 10]   # room for the standoff screws
        duct = prism_x(ccw([(YI0 - 1, ZTOPBACK + WALL_R), (YI0 + 3.0, ZTOPBACK + WALL_R), (YI0 + 3.0 + FIN_Z - ZTOPBACK - WALL_R, FIN_Z + 0.1),
                            (YI0 - 1, FIN_Z + 0.1)]), -99, 199)          # air still reaches the slots in the front half's top wall
        # solid on the slope, where it broke; ribs with air channels between them across the upper back, set between the exhaust slots
        ribs = union([box(xc - 1.3, xc + 1.3, -99, 199, -99, 99) for xc in (50.05 + 7.8 * j for j in range(-6, 5))])
        thick = ((prism_x(prof, -99, 199) ^ room) - union(cut + heads + [duct])) ^ (ribs + box(-99, 199, RIB_Y, 199, -99, 99))
        return union([m, feats, thick] + tabs + feet)

    def print_pose(name, m):
        m = m.rotate([180, 0, 0]) if name == "front" else m.transform(P2W)
        b = m.bounding_box()
        return m.translate([-b[0], -b[1], -b[2]])

    return SimpleNamespace(**locals())


class _Shell(Design):
    stack = PI5_HYPERPIXEL
    flat = False
    material = "ASA or PETG, 0.4 mm nozzle, 0.2 mm layers, 6 walls, 40% gyroid infill"
    defaults = {"wall": 4.0, "frame": 8.5, "mark": 11.0}   # mark: radius of the kami flower on the rear, 0 for none

    def make(self):
        self.s = shell(self.stack, flat=self.flat, **self.params)
        return {"front": self.s.front(), "rear": self.s.rear()}

    def print_pose(self, name, m):
        return self.s.print_pose(name, m)

    def checks(self):
        s, zt = self.s, self.stack.board.thickness
        bx, by = self.stack.board.size
        P = self.parts(); f, r = P["front"], P["rear"]
        H = self.stack.solids()
        out = []
        def area(part, bx_): return part.__xor__(box(*bx_)).volume() / 0.05
        a = area(r, (0, bx, 0, by, -0.05, 0)); out.append(Result("Rests under the board", a > 40, f"{a:.1f} mm2"))
        a = area(r, (0, bx, by - 1, by, zt + 0.25, zt + 0.30)); out.append(Result("Hooks over the header edge", a > 4, f"{a:.1f} mm2"))
        a = area(r, (0, 1, 0, by, zt + 0.25, zt + 0.30)); out.append(Result("Hooks over the card edge", a > 3, f"{a:.1f} mm2"))
        a = min(area(r, (56.9, 57.9, y / 2 - 0.05, y / 2, -99, 99)) for y in range(-50, -3))
        out.append(Result("Shoulder keeps its thickness all the way up", a > 3.3, f"thinnest {a:.1f} mm between the plugs and the top"))
        hw = union(list(H.values())) + r
        far = max(overlap(f.translate([0, 0, dz]), hw) for dz in [2.0 + 0.5 * k for k in range(66)])
        near = max(overlap(f.translate([0, 0, dz]), hw) for dz in (0.5, 1.0, 1.5))
        out.append(Result("Front half slides straight on", far < 1e-3,
                          f"touches nothing until the last 2 mm ({far:.2f} mm3), then the snap beads engage ({near:.1f} mm3)"))
        pcb = H["board"]
        lifted, home = overlap(pcb.translate([0, -0.9, 0]), r), overlap(pcb, r)
        out.append(Result("Board drops in and slides under the hooks", lifted < 1e-3 and home < 1e-3, f"overlap {lifted:.3f} / {home:.3f} mm3"))
        if not self.flat:
            masses = [(46, 28, 3.0), (72, 16.5, 20.0)]            # board, display: grams, y, z
            for m_, dens in ((f, 0.75), (r, 0.9)):                 # printed halves, effective g/cm3
                cg = to_trimesh(m_).center_mass; masses.append((m_.volume() / 1000 * dens, cg[1], cg[2]))
            wY = lambda y, z: s.sn * y + s.cs * z
            wZ = lambda y, z: -s.cs * y + s.sn * z
            M = sum(m for m, _, _ in masses); Yc = sum(m * wY(y, z) for m, y, z in masses) / M
            rear_tip = s.w(s.ydesk(s.ZPI), s.ZPI)[0] - s.FOOT_E
            y = s.ACT[2]
            arm = abs((wY(y, s.STACK) - rear_tip) * (-s.sn) - (wZ(y, s.STACK) - s.U_D) * (-s.cs))
            g = M * (Yc - rear_tip) / arm
            out.append(Result("Stays put when the top of the screen is pressed", g > 45, f"tips at about {g:.0f} g; assembled mass about {M:.0f} g"))
        return out


class HomePod(_Shell):
    key = "homepod"
    title = "Home pod"
    summary = "Standing desk or bedside pod: leans back 12 degrees on a blunt foot, ports on the rear shoulder."
    defaults = {**_Shell.defaults, "lean": 12.0, "foot_reach": 18.0}
    print_notes = "Rear half prints standing on its base, with support under the top edge of the plug opening (a 40 mm bridge). Front half prints face-down."
    show_pose = ((1, 0, 0), (0, 0.20791169, 0.9781476), (0, -0.9781476, 0.20791169))   # leaning back 12 degrees
    show_front, show_rear, show_exploded = (58, 16), (-122, 20), (-150, 18)


class Slab(_Shell):
    key = "slab"
    title = "Slab"
    summary = "Flat hand-held case: same two halves without the foot, rounded all round, four low feet."
    flat = True
    print_notes = "Rear half prints standing on its long edge: 5 mm brim, and support under the top edge of the plug opening (a 40 mm bridge). Front half prints face-down."
    show_pose = ((-1, 0, 0), (0, -1, 0), (0, 0, 1))
    show_rear_pose = ((1, 0, 0), (0, -1, 0), (0, 0, -1))   # turned over, to see the underside
    show_front, show_rear, show_exploded = (-118, 34), (-118, 34), (-120, 20)
    show_inside = ("rear", (-62, 38))
