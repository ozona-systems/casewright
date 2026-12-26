"""Draws the pictures in the README from the designs, each for a light and a dark page. ./kami images

Nothing here is a drawing of a case: every case, board and cross-section is the model itself, traced to flat color.
"""
from pathlib import Path

import cv2
import numpy as np

from casewright import registry
from casewright.render import _camera, _tris

HERE = Path(__file__).parent
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

DARK = {"card": "#0f1922", "line": "#2a4350", "ink": "#f4eee6", "dim": "#a3b6bb", "yes": "#8be9c9", "sun": "#ffd27f",
        "sky": ("#0b1522", "#1b4152", "#d9825f"), "ridges": ("#2f6470", "#21495a", "#163344", "#0d1f2d")}
LIGHT = {"card": "#faf7ef", "line": "#d3d5c8", "ink": "#1b2a33", "dim": "#566a70", "yes": "#14735a", "sun": "#f0a13c",
         "sky": ("#e3f0ea", "#fbecd2", "#f6b48e"), "ridges": ("#8fbdb8", "#5f979a", "#3c6f7a", "#234a58")}
OUTLINE = "#1a1020"
RAMPS = {   # five tones from shadow to light
    "case": ("#4a2538", "#85404a", "#b85a4c", "#e08a5c", "#f6bd86"),
    "glass": ("#0b1620", "#0e212b", "#12303a", "#1b4650", "#24565f"),
    "board": ("#0f3d3c", "#175653", "#1f706a", "#2b8d82", "#46ad9d"),
    "metal": ("#4d5563", "#6d7787", "#919cab", "#b6c0cb", "#dbe3e8"),
    "dark": ("#0c0f18", "#131826", "#1b2233", "#262f43", "#343f55"),
}
MATERIAL = {"board": "board", "hat_panel": "glass", "hat": "dark", "gpio": "dark", "standoffs": "dark", "microsd": "dark"}
LAMP = np.array([-.42, .72, .55]) / np.linalg.norm([-.42, .72, .55])     # over the viewer's left shoulder

# The names as outlines, from Inter (SIL Open Font License): a picture on GitHub can't load a font.
WORDMARK = (
    "M28.2 1Q20.6 1 15.1 -2.3Q9.6 -5.5 6.6 -11.3Q3.6 -17.2 3.6 -24.9Q3.6 -32.7 6.6 -38.5Q9.6 -44.3 15.1 -47.6Q20.6 "
    "-50.9 28.2 -50.9Q37.2 -50.9 43.1 -46.4Q49.1 -41.9 50.5 -34.1L38 -31.8Q37.2 -35.7 34.7 -38Q32.3 -40.2 28.3 "
    "-40.2Q23 -40.2 20.2 -36Q17.4 -31.8 17.4 -24.9Q17.4 -18.2 20.2 -13.9Q23 -9.6 28.3 -9.6Q32.3 -9.6 34.8 -12Q37.3 "
    "-14.3 38.1 -18.4L50.6 -16.1Q49.2 -8.1 43.2 -3.6Q37.2 1 28.2 1ZM70.7 1Q63.5 1 58.7 -2.8Q54 -6.6 54 -14.1Q54 -19.7"
    " 56.7 -22.9Q59.4 -26.1 63.7 -27.5Q68 -29 72.9 -29.5Q79.4 -30.1 82.3 -30.8Q85.1 -31.5 85.1 -34V-34.2Q85.1 -37.4 "
    "83.1 -39.1Q81 -40.9 77.3 -40.9Q73.3 -40.9 71 -39.2Q68.6 -37.5 67.8 -35.1L55.4 -37.2Q57.4 -43.7 63.1 -47.3Q68.9 "
    "-50.9 77.3 -50.9Q82.7 -50.9 87.6 -49.1Q92.4 -47.4 95.5 -43.7Q98.6 -39.9 98.6 -33.8V0H85.8V-7H85.4Q83.5 -3.5 79.9"
    " -1.2Q76.3 1 70.7 1ZM74.5 -8.5Q79.2 -8.5 82.2 -11.2Q85.2 -14 85.2 -18V-23.4Q84.4 -22.8 82.6 -22.4Q80.8 -22 78.7 "
    "-21.6Q76.7 -21.3 75.2 -21.1Q71.5 -20.6 69.2 -19Q66.9 -17.4 66.9 -14.4Q66.9 -11.5 69.1 -10Q71.2 -8.5 74.5 "
    "-8.5ZM126.8 1Q117.8 1 111.9 -2.9Q105.9 -6.7 104.6 -13.7L117.2 -15.9Q119.1 -8.9 127.2 -8.9Q131.1 -8.9 133.3 "
    "-10.4Q135.6 -11.8 135.6 -14.1Q135.6 -17.9 129.1 -19.2L120.4 -21Q105.9 -24 105.9 -35.3Q105.9 -42.5 111.7 "
    "-46.7Q117.5 -50.9 127.1 -50.9Q136 -50.9 141.3 -47.2Q146.6 -43.6 148 -37.5L136 -35.4Q135.2 -37.9 133.1 "
    "-39.6Q130.9 -41.2 127.2 -41.2Q123.9 -41.2 121.7 -39.8Q119.4 -38.4 119.4 -36.1Q119.4 -34.2 120.9 -32.9Q122.3 "
    "-31.6 125.9 -30.9L134.9 -29.1Q149.3 -26.1 149.3 -15.5Q149.3 -10.6 146.4 -6.9Q143.5 -3.1 138.5 -1.1Q133.4 1 126.8"
    " 1ZM177.9 1Q170.2 1 164.7 -2.2Q159.1 -5.3 156.1 -11.1Q153.1 -16.9 153.1 -24.8Q153.1 -32.6 156.1 -38.5Q159.1 "
    "-44.3 164.5 -47.6Q169.9 -50.9 177.2 -50.9Q183.8 -50.9 189.1 -48.1Q194.5 -45.3 197.6 -39.6Q200.8 -34 200.8 "
    "-25.4V-21.6H166.4Q166.7 -15.5 169.9 -12.3Q173.1 -9.2 178.1 -9.2Q181.7 -9.2 184.2 -10.7Q186.8 -12.2 187.8 "
    "-15.1L200.1 -12.8Q198.2 -6.6 192.4 -2.8Q186.7 1 177.9 1ZM166.5 -30.1H187.8Q187.3 -34.9 184.7 -37.8Q182 -40.7 "
    "177.4 -40.7Q172.5 -40.7 169.7 -37.7Q166.9 -34.7 166.5 -30.1ZM217.3 0 202.5 -50.2H216.6L221 -31.7Q221.9 -27.5 "
    "222.9 -22.7Q224 -17.9 225.1 -12.3Q226.1 -17.7 227.2 -22.6Q228.4 -27.4 229.4 -31.7L234 -50.2H246.4L250.9 "
    "-31.7Q251.8 -27.4 253 -22.6Q254.1 -17.8 255.2 -12.2Q256.1 -17.8 257.2 -22.6Q258.2 -27.4 259.2 -31.7L263.6 "
    "-50.2H277.9L263 0H249.3L243.7 -19.4Q242.8 -22.6 241.9 -26.6Q241 -30.7 240.1 -34.6Q239.3 -30.7 238.4 -26.6Q237.5 "
    "-22.6 236.6 -19.4L231 0ZM281.8 0V-50.2H294.9V-41.5H295.4Q296.8 -46.1 300 -48.5Q303.3 -50.9 307.5 -50.9Q309.8 "
    "-50.9 311.9 -50.4V-38.4Q311 -38.7 309.3 -38.9Q307.5 -39.1 306 -39.1Q301.4 -39.1 298.3 -36.2Q295.3 -33.2 295.3 "
    "-28.6V0ZM316.1 0V-50.2H329.6V0ZM322.8 -56.8Q319.8 -56.8 317.6 -58.8Q315.5 -60.8 315.5 -63.7Q315.5 -66.6 317.6 "
    "-68.6Q319.8 -70.6 322.8 -70.6Q325.9 -70.6 328.1 -68.6Q330.2 -66.6 330.2 -63.7Q330.2 -60.8 328.1 -58.8Q325.9 "
    "-56.8 322.8 -56.8ZM360.2 19.9Q350.7 19.9 345 16.4Q339.2 12.9 337.6 7.5L349.1 4.3Q350.1 6.4 352.6 8.2Q355.2 10.1 "
    "360.1 10.1Q365.2 10.1 368.2 7.7Q371.1 5.3 371.1 0.4V-8.9H370.1Q368.7 -5.8 365.5 -3.3Q362.3 -0.7 356.2 -0.7Q350.5"
    " -0.7 345.9 -3.4Q341.2 -6 338.5 -11.5Q335.7 -16.9 335.7 -25.2Q335.7 -33.7 338.5 -39.4Q341.3 -45.1 346 -48Q350.6 "
    "-50.9 356.2 -50.9Q360.4 -50.9 363.3 -49.4Q366.2 -48 367.9 -45.9Q369.7 -43.8 370.6 "
    "-41.8H371.2V-50.2H384.5V-0.4Q384.5 6.4 381.3 10.9Q378.2 15.4 372.7 17.6Q367.2 19.9 360.2 19.9ZM360.4 -11Q365.5 "
    "-11 368.4 -14.8Q371.2 -18.6 371.2 -25.3Q371.2 -32 368.4 -36Q365.6 -40.1 360.4 -40.1Q355.1 -40.1 352.3 "
    "-35.9Q349.6 -31.8 349.6 -25.3Q349.6 -18.7 352.3 -14.8Q355.1 -11 360.4 -11ZM406.2 "
    "-29.1V0H392.8V-66.9H406V-40.6Q408.2 -45.5 411.9 -48.2Q415.7 -50.9 421.3 -50.9Q429.1 -50.9 433.8 -45.8Q438.6 "
    "-40.8 438.6 -31.9V0H425.1V-29.6Q425.1 -34.3 422.7 -36.9Q420.2 -39.6 416 -39.6Q411.7 -39.6 409 -36.8Q406.2 -34.1 "
    "406.2 -29.1ZM471.8 -50.2V-39.9H462.4V-14.7Q462.4 -10 467 -10Q467.7 -10 469.1 -10.2Q470.5 -10.4 471.2 -10.6L473.2"
    " -0.5Q470.9 0.2 468.7 0.4Q466.5 0.7 464.4 0.7Q456.9 0.7 452.9 -2.9Q448.9 -6.6 448.9 "
    "-13.5V-39.9H442V-50.2H448.9V-62.2H462.4V-50.2Z"
)
OZONA = (
    "M7.7 0.2C11.5 0.2 14.4 -2.6 14.4 -7.3C14.4 -12 11.5 -14.7 7.7 -14.7C3.9 -14.7 1 -12 1 -7.3C1 -2.6 3.9 0.2 7.7 "
    "0.2ZM7.7 -2.1C5.3 -2.1 3.6 -4 3.6 -7.3C3.6 -10.6 5.3 -12.4 7.7 -12.4C10.1 -12.4 11.7 -10.6 11.7 -7.3C11.7 -3.9 "
    "10.1 -2.1 7.7 -2.1ZM19.5 0H30.3V-2.2H25.5C24.5 -2.2 23.6 -2.2 22.6 -2.1C23.2 -2.9 23.8 -3.6 24.2 -4.3L30.2 "
    "-12.9V-14.6H19.5V-12.4H24.4C25.3 -12.4 26.3 -12.4 27.2 -12.4C26.7 -11.7 26.1 -11.1 25.6 -10.4L19.5 -1.6ZM42.1 "
    "0.2C45.9 0.2 48.8 -2.6 48.8 -7.3C48.8 -12 45.9 -14.7 42.1 -14.7C38.3 -14.7 35.4 -12 35.4 -7.3C35.4 -2.6 38.3 0.2"
    " 42.1 0.2ZM42.1 -2.1C39.7 -2.1 38 -4 38 -7.3C38 -10.6 39.7 -12.4 42.1 -12.4C44.5 -12.4 46.2 -10.6 46.2 -7.3C46.2"
    " -3.9 44.5 -2.1 42.1 -2.1ZM54.3 0H56.9V-7.2C56.9 -8 56.8 -9.6 56.7 -11.4C57.7 -9.5 58.2 -8.4 59 -7.2L63.6 "
    "0H66.5V-14.6H63.9V-6.9C63.9 -6 63.9 -4.6 64 -3.1C63.4 -4.6 62.8 -5.7 62.2 -6.5L57.2 -14.6H54.3ZM71.5 0H74.3L75.5"
    " -3.6H80.9L82.2 0H85L79.9 -14.6H76.5ZM76.2 -5.7 76.8 -7.6C77.2 -8.9 77.7 -10.5 78.2 -12.5C78.7 -10.5 79.2 -8.9 "
    "79.6 -7.6L80.2 -5.7ZM103.1 0.2C106.6 0.2 108.6 -1.5 108.6 -4.1C108.6 -6.6 106.5 -7.7 104.4 -8.3L103 -8.6C101.8 "
    "-8.9 100.5 -9.4 100.5 -10.6C100.5 -11.7 101.5 -12.5 103.2 -12.5C104.7 -12.5 105.8 -11.8 105.9 -10.6H108.4C108.4 "
    "-13 106.3 -14.7 103.2 -14.7C100.2 -14.7 97.9 -13 97.9 -10.5C97.9 -8.4 99.3 -7.2 101.8 -6.6L103.4 -6.1C105 -5.7 "
    "106 -5.2 106 -4.1C106 -2.9 104.8 -2 103.1 -2C101.5 -2 100.2 -2.7 100.1 -4.3H97.5C97.6 -1.4 99.7 0.2 103.1 "
    "0.2ZM118.4 0H121V-5.6L126.4 -14.6H123.3L120.8 -10C120.4 -9.3 120.1 -8.6 119.8 -7.8C119.4 -8.6 119.1 -9.2 118.7 "
    "-10L116.1 -14.6H113.1L118.4 -5.6ZM136.4 0.2C139.9 0.2 141.9 -1.5 141.9 -4.1C141.9 -6.6 139.8 -7.7 137.6 "
    "-8.3L136.3 -8.6C135.1 -8.9 133.8 -9.4 133.8 -10.6C133.8 -11.7 134.8 -12.5 136.4 -12.5C138 -12.5 139.1 -11.8 "
    "139.2 -10.6H141.7C141.7 -13 139.6 -14.7 136.5 -14.7C133.4 -14.7 131.2 -13 131.2 -10.5C131.2 -8.4 132.6 -7.2 135 "
    "-6.6L136.7 -6.1C138.3 -5.7 139.3 -5.2 139.3 -4.1C139.3 -2.9 138.1 -2 136.4 -2C134.8 -2 133.5 -2.7 133.3 "
    "-4.3H130.8C130.9 -1.4 133 0.2 136.4 0.2ZM146.7 -12.4H151.2V0H153.8V-12.4H158.2V-14.6H146.7ZM163.5 "
    "0H173V-2.2H166.1V-6.3H172.5V-8.4H166.1V-12.4H173V-14.6H163.5ZM178.6 0H181.2V-7.3C181.2 -8.4 181.1 -10.5 181.1 "
    "-12.1C181.6 -10.2 182.2 -8.3 182.6 -7.3L185.3 0H187.5L190.2 -7.3C190.5 -8.3 191.1 -10.3 191.6 -12.2C191.6 -10.5 "
    "191.5 -8.4 191.5 -7.3V0H194.1V-14.6H190.2L187.5 -7C187.2 -6.2 186.7 -4.4 186.4 -2.9C186.1 -4.4 185.6 -6.2 185.3 "
    "-7L182.6 -14.6H178.6ZM205.2 0.2C208.7 0.2 210.7 -1.5 210.7 -4.1C210.7 -6.6 208.6 -7.7 206.4 -8.3L205.1 "
    "-8.6C203.9 -8.9 202.6 -9.4 202.6 -10.6C202.6 -11.7 203.6 -12.5 205.2 -12.5C206.8 -12.5 207.8 -11.8 208 "
    "-10.6H210.5C210.4 -13 208.4 -14.7 205.2 -14.7C202.2 -14.7 199.9 -13 199.9 -10.5C199.9 -8.4 201.4 -7.2 203.8 "
    "-6.6L205.5 -6.1C207 -5.7 208.1 -5.2 208.1 -4.1C208.1 -2.9 206.9 -2 205.2 -2C203.5 -2 202.2 -2.7 202.1 "
    "-4.3H199.5C199.7 -1.4 201.8 0.2 205.2 0.2Z"
)

# Mesas, far to near: x, y pairs across an 800 wide picture
RIDGES = (
    (0, 214, 40, 214, 54, 196, 150, 196, 164, 214, 262, 218, 420, 214, 432, 200, 500, 200, 512, 214, 640, 218, 800, 210),
    (0, 240, 120, 244, 220, 240, 236, 220, 330, 220, 346, 242, 470, 246, 800, 238),
    (0, 262, 200, 268, 440, 260, 470, 260, 800, 262),
    (0, 290, 180, 284, 420, 294, 640, 286, 800, 292),
)


class View:
    """The camera on a set of solids, and where they land in a picture."""

    def __init__(self, solids, pose, angle, width, height, res=4):
        self.pose, self.m, self.res = np.asarray(pose, float), _camera(*angle), res
        p = np.concatenate([_tris(m, self.pose).reshape(-1, 3) for m in solids]) @ self.m.T
        self.lo, hi = p.min(0), p.max(0)
        self.s = min(width / (hi[0] - self.lo[0]), height / (hi[1] - self.lo[1])) * res
        self.w, self.h = (int(n * self.s) + 9 for n in (hi - self.lo)[:2])

    def slide(self, dz):
        """How far a part moves in the picture when it moves dz along its own z axis."""
        d = self.m @ self.pose @ np.array([0, 0, dz])
        return d[0] * self.s / self.res, -d[1] * self.s / self.res

    def shoot(self, items):
        """[(solid, material)] -> depth, and material * 5 + tone, for each pixel."""
        depth, tone = np.full((self.h, self.w), -1e9, np.float32), np.full((self.h, self.w), -1, np.int16)
        names = list(RAMPS)
        for solid, material in items:
            p = _tris(solid, self.pose) @ self.m.T
            n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            size = np.linalg.norm(n, axis=1)
            seen = (size > 1e-9) & (n[:, 2] > 1e-6 * size)
            lit = n @ LAMP / np.maximum(size, 1e-9)
            shade = np.clip((lit * .5 + .5) ** 1.35 * 5.4, 0, 4).astype(int) + names.index(material) * 5
            px, py = (p[..., 0] - self.lo[0]) * self.s + 4, self.h - 4 - (p[..., 1] - self.lo[1]) * self.s
            for i in np.flatnonzero(seen):
                x, y, z = px[i], py[i], p[i, :, 2]
                x0, x1 = max(int(x.min()), 0), min(int(np.ceil(x.max())), self.w - 1)
                y0, y1 = max(int(y.min()), 0), min(int(np.ceil(y.max())), self.h - 1)
                d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
                if abs(d) < 1e-9 or x1 < x0 or y1 < y0:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
                b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
                deep = a * z[0] + b * z[1] + (1 - a - b) * z[2]
                box = np.s_[y0:y1 + 1, x0:x1 + 1]
                hit = (a >= -1e-4) & (b >= -1e-4) & (a + b <= 1.0001) & (deep > depth[box])
                depth[box][hit], tone[box][hit] = deep[hit], shade[i]
        return depth, tone

    def path(self, mask, slack=.9, least=14):
        d = []
        for c in cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
            q = cv2.approxPolyDP(c, slack, True)[:, 0] / self.res
            if len(q) > 2 and cv2.contourArea(c) >= least * self.res:
                d.append("M" + " ".join(f"{a:.1f} {b:.1f}".replace(".0", "") for a, b in q) + "z")
        return "".join(d)

    def paint(self, depth, tone, keep=None):
        """The shot as flat shapes with a dark outline, or only the pixels in keep."""
        on = (tone >= 0) if keep is None else (tone >= 0) & keep
        edge = np.zeros(on.shape, np.uint8)
        edge[:, 1:-1] |= np.abs(np.diff(depth, 2, axis=1)) > .4       # a step or a crease, not a slope
        edge[1:-1] |= np.abs(np.diff(depth, 2, axis=0)) > .4
        edge = cv2.dilate(edge, np.ones((3, 3), np.uint8)).astype(bool) & on
        out = [f'<path d="{self.path(on)}" fill="{OUTLINE}" stroke="{OUTLINE}" stroke-width="2.4" stroke-linejoin="round"/>']
        for v in np.unique(tone[on]):
            fill = RAMPS[list(RAMPS)[v // 5]][v % 5]
            out.append(f'<path d="{self.path((tone == v) & on)}" fill="{fill}" stroke="{fill}" stroke-width=".35" fill-rule="evenodd"/>')
        out.append(f'<path d="{self.path(edge, .8, 4)}" fill="{OUTLINE}" fill-rule="evenodd" opacity=".8"/>')
        return "".join(out)


def pose_of(d, view):
    pose = getattr(d, "show_pose", np.eye(3))
    return getattr(d, "show_rear_pose", pose) if view == "rear" else pose


def hardware(d):
    return [(m, MATERIAL.get(n, "metal")) for n, m in d.stack.solids().items()]


def shot(d, view, width, height, lift=36.0):
    """One design as (svg, width, height). view: front, rear or exploded."""
    parts = list(d.parts().values())
    apart = lift if view == "exploded" else 0
    items = [(m.translate([0, 0, apart * (len(parts) - 1 - 2 * i)]), "case") for i, m in enumerate(parts)] + hardware(d)
    v = View([m for m, _ in items], pose_of(d, view), getattr(d, "show_" + view), width, height)
    return v.paint(*v.shoot(items)), v.w / v.res, v.h / v.res


def closing(d, width, height, lift=36.0):
    """A design whose halves close on the hardware and open again: (svg, width, height).

    Each half is cut into what shows in front of the hardware and what it hides, so nothing pokes through on the way."""
    front, rear = d.parts().values()
    apart = [front.translate([0, 0, lift]), rear.translate([0, 0, -lift])]
    v = View(apart + [m for m, _ in hardware(d)], pose_of(d, "exploded"), d.show_exploded, width, height)
    hw = v.shoot(hardware(d))
    back, near = [], []
    for name, half, dz in (("lo", rear, -lift), ("up", front, lift)):
        s = v.shoot([(half, "case")])
        hidden = (hw[1] >= 0) & (s[0] < hw[0])
        hidden = cv2.morphologyEx(cv2.dilate(hidden.astype(np.uint8), np.ones((3, 3), np.uint8)), cv2.MORPH_OPEN, np.ones((3, 3))) > 0
        # everything on the far side of the half goes behind the hardware, not only what is covered when it's closed
        x, y = v.slide(dz)
        style = f"--x:{x:.1f}px;--y:{y:.1f}px"
        back.append(f'<g class="part" style="{style}">{v.paint(*s)}</g>')
        near.append(f'<g class="part" style="{style}">{v.paint(*s, ~hidden)}</g>')
    css = (".part{transform:translate(var(--x),var(--y));animation:close 9s cubic-bezier(.6,0,.3,1) infinite}"
           "@keyframes close{0%,38%{transform:translate(var(--x),var(--y))}52%,80%{transform:none}"
           "94%,100%{transform:translate(var(--x),var(--y))}}@media(prefers-reduced-motion:reduce){.part{animation:none}}")
    return f"<style>{css}</style>{back[0]}{back[1]}{v.paint(*hw)}{near[0]}{near[1]}", v.w / v.res, v.h / v.res


def text(x, y, s, fill, size=22, weight=400, font=SANS, anchor="start"):
    return (f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{s}</text>')


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">\n'
            f"<title>{title}</title>\n" + "\n".join(body) + "\n</svg>\n")


def card(c, h):
    return ('<defs><pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">'
            f'<circle cx="8" cy="8" r="1" fill="{c["dim"]}" opacity=".28"/></pattern></defs>'
            f'<rect x="1" y="1" width="798" height="{h - 2}" rx="16" fill="{c["card"]}"/>'
            f'<rect x="1" y="1" width="798" height="{h - 2}" rx="16" fill="url(#dots)" stroke="{c["line"]}" stroke-width="2"/>')


def place(drawing, cx, cy):
    g, w, h = drawing
    return f'<g transform="translate({cx - w / 2:.1f} {cy - h / 2:.1f})">{g}</g>'


def hero(c, art):
    a, b, d = c["sky"]
    out = [f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>'
           f'<stop offset=".48" stop-color="{b}"/><stop offset=".78" stop-color="{d}"/></linearGradient>'
           '<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">'
           f'<circle cx="8" cy="8" r="1" fill="{c["ink"]}" opacity=".2"/></pattern>'
           # the ground is printed: one line a layer
           '<pattern id="layers" width="800" height="5" patternUnits="userSpaceOnUse">'
           '<path d="M0 .5H800" stroke="#fff" stroke-opacity=".13"/></pattern>'
           '<clipPath id="card"><rect width="800" height="320" rx="16"/></clipPath></defs>',
           '<g clip-path="url(#card)"><rect width="800" height="320" fill="url(#sky)"/>'
           '<rect width="800" height="320" fill="url(#dots)"/>']
    out.append(f'<circle cx="566" cy="206" r="40" fill="{c["sun"]}"/>')
    for points, fill in zip(RIDGES, c["ridges"], strict=True):
        shape = f'M{" ".join(map(str, points))} 800 320 0 320z'
        out.append(f'<path d="{shape}" fill="{fill}"/><path d="{shape}" fill="url(#layers)"/>')
    out.append(f'<path d="M664 10V310" stroke="{c["ink"]}" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round" opacity=".55"/>')
    out.append(place(art["closing"], 664, 160))
    out.append(f'<path transform="translate(42 112)" fill="{c["ink"]}" d="{WORDMARK}"/>')
    out.append(text(47, 157, "Printable cases for single-board computers", c["ink"], 23, 500) + "</g>")
    return svg(800, 320, "casewright: printable cases for single-board computers", out)


def lineup(key):
    def draw(c, art):
        out = [card(c, 300)]
        for x, view, label in ((146, "front", "front"), (404, "rear", "back"), (658, "exploded", "taken apart")):
            out.append(place(art[key, view], x, 132))
            out.append(text(x, 280, label, c["dim"], 22, anchor="middle"))
        return svg(800, 300, f"{registry.design(key).title}, from the front, from the back and taken apart", out)
    return draw


def steps(c, art):
    out = [card(c, 250)]
    for i, (name, note) in enumerate((("Parts", "the drawings"), ("Stack", "what sits on what"), ("Design", "the plastic"),
                                      ("Checks", "does it fit?"))):
        x = 106 + i * 196
        out.append(text(x, 200, name, c["ink"], 24, 600, anchor="middle") + text(x, 228, note, c["dim"], 19, anchor="middle"))
        if i:
            out.append(f'<path d="M{x - 112} 92h22m-8 -7 8 7-8 7" fill="none" stroke="{c["dim"]}" stroke-width="2.5" '
                       'stroke-linecap="round" stroke-linejoin="round"/>')
        if i < 3:
            out.append(place(art["step", i], x, 92))
    x = 106 + 3 * 196
    for j, label in enumerate(("no contact", "ports open", "goes together", "sits on the bed")):
        y = 48 + j * 31
        out.append(f'<path d="M{x - 72} {y}l5 5 10-11" fill="none" stroke="{c["yes"]}" stroke-width="3.5" stroke-linecap="round" '
                   f'stroke-linejoin="round"/>' + text(x - 48, y + 6, label, c["ink"], 19))
    return svg(800, 250, "Parts go into a stack, a design is built around the stack, and the checks decide whether it can be printed", out)


def section(c, art):
    """The slab cut through its USB 2 jacks, and the room the design has to leave for the plug."""
    d, k, y = registry.design("slab"), 5.6, 47.0
    x0, z1 = -5.2, 25.1

    def cut(m):
        polys = m.rotate([90, 0, 0]).slice(y).to_polygons()        # turned so that y is up, and -z runs along the page
        return "".join("M" + " ".join(f"{40 + (a - x0) * k:.1f} {62 + (z1 + b) * k:.1f}" for a, b in p) + "z" for p in polys)

    out = [card(c, 322)]
    jack = d.stack.corridors()["USB 2 stack"]
    out.append(f'<path d="{cut(jack)}" fill="{c["yes"]}" fill-opacity=".16" stroke="{c["yes"]}" stroke-width="2" stroke-dasharray="6 5"/>')
    for n, m in d.stack.solids().items():
        p = cut(m)
        if p:
            ramp = RAMPS[MATERIAL.get(n, "metal")]
            out.append(f'<path d="{p}" fill="{ramp[3]}" stroke="{OUTLINE}" stroke-width="1.5"/>')
    out.append(f'<path d="{cut(d.parts()["rear"])}" fill="{RAMPS["case"][2]}" stroke="{OUTLINE}" stroke-width="1.5" fill-rule="evenodd"/>'
               f'<path d="{cut(d.parts()["front"])}" fill="{RAMPS["case"][3]}" stroke="{OUTLINE}" stroke-width="1.5" fill-rule="evenodd"/>')
    px = lambda a: 40 + (a - x0) * k      # noqa: E731
    pz = lambda b: 62 + (z1 - b) * k      # noqa: E731
    out.append(text(px(38), 42, "screen", c["dim"], 20, anchor="middle") + text(px(104), pz(10.4) + 7, "kept open for", c["ink"], 20, 500, anchor="middle"))
    out.append(text(px(104), pz(10.4) + 31, "the plug", c["ink"], 20, 500, anchor="middle"))
    out.append(text(px(36), pz(10), "air", c["dim"], 20, anchor="middle") + text(px(38), 296, "slab, cut through the USB jacks", c["dim"], 20, anchor="middle"))
    return svg(800, 322, "The slab cut through its USB jacks: the case stays clear of the space a plug needs", out)


def ozona(c, art):
    return svg(272, 40, "Ozona Systems", [
        f'<g transform="translate(4 4)" fill="none" stroke="{c["ink"]}" stroke-width="2" stroke-linejoin="round" '
        'stroke-linecap="round"><rect x="1" y="1" width="30" height="30" rx="8"/>'
        f'<circle cx="21" cy="11" r="4" fill="{c["sun"]}" stroke="none"/><path d="M4 23h5l2-4h7l2 4h8"/></g>',
        f'<path transform="translate(50 27.3)" fill="{c["ink"]}" d="{OZONA}"/>'])


def pictures():
    slab = registry.design("slab")
    art = {"closing": closing(slab, 236, 296)}
    for key in registry.designs():
        for view, w in (("front", 236), ("rear", 236), ("exploded", 220)):
            art[key, view] = shot(registry.design(key), view, w, 222)
    pose, hw = pose_of(slab, "front"), slab.stack.solids()
    board = {n: m for n, m in hw.items() if not n.startswith(("hat", "standoffs"))}
    for i, solids in enumerate((board, hw)):
        v = View(list(solids.values()), pose, slab.show_exploded[:1] + (34,), 150, 120)
        art["step", i] = v.paint(*v.shoot([(m, MATERIAL.get(n, "metal")) for n, m in solids.items()])), v.w / v.res, v.h / v.res
    art["step", 2] = shot(slab, "front", 150, 120)
    draws = {"hero": hero, "steps": steps, "section": section, "ozona": ozona} | {k: lineup(k) for k in registry.designs()}
    return {f"{name}-{mode}.svg": draw(c, art) for name, draw in draws.items() for mode, c in (("dark", DARK), ("light", LIGHT))}


if __name__ == "__main__":
    for name, picture in pictures().items():
        (HERE / name).write_text(picture, encoding="utf-8")
