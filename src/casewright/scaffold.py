"""Starting points for a new part or design: `casewright new part my-board`."""
import os
import re

PART = '''"""{name}. Say which way x and y run, as in raspberry_pi_5.py."""
from .base import Feature, Part

T = 1.6  # PCB thickness

PART = Part(
    key="{key}",
    name="{name}",
    maker="",
    kind="board",                  # "board", or "hat" for anything that mounts over a board
    size=(0.0, 0.0),               # PCB outline (x, y)
    thickness=T,
    corner_radius=0.0,
    holes=(),                      # mounting hole centres: ((x, y), ...)
    features=(
        # One per connector, slot, button or light. body = the component, access = the space to keep open.
        # Feature("usbc", "USB-C plug and cable", at=11.2,
        #         body=(6.7, 15.7, -1.0, 6.4, T, T + 3.2), access=(5.0, 17.4, -60, -0.4, T - 1.65, T + 4.85)),
    ),
    sources=(),                    # link the maker's mechanical drawing
    unverified=(),                 # anything measured or estimated
)
'''

DESIGN = '''"""{name}: what it is for, and how it prints."""
from manifold3d import Manifold

from ..design import Design
from ..geom import slab, union
from ..parts.raspberry_pi_5 import PART as BOARD
from ..stack import Stack


class {cls}(Design):
    key = "{key}"
    title = "{name}"
    summary = ""
    stack = Stack(BOARD)           # or Stack(BOARD, HAT, gap=...)
    defaults = {{"wall": 2.0, "clearance": 0.4, "lift": 3.0}}
    print_notes = ""

    def make(self):
        wall, c, lift = (self.params[k] for k in ("wall", "clearance", "lift"))
        x, y = self.stack.board.size
        r = self.stack.board.corner_radius + c
        tray = slab(-c - wall, x + c + wall, -c - wall, y + c + wall, r + wall, -lift - wall, 1.2)
        tray -= slab(-c, x + c, -c, y + c, r, -lift, 5)
        posts = [Manifold.cylinder(lift + 0.1, 3.0, 3.0, 32).translate([hx, hy, -lift - 0.1]) for hx, hy in self.stack.board.holes]
        return {{"tray": union([tray] + posts) - union(self.stack.corridors().values())}}
'''


def new(kind, key, folder=None):
    """Write a starting file for a part or design. Returns its path."""
    if kind not in ("part", "design"):
        raise ValueError("kind is 'part' or 'design'")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", key):
        raise ValueError("use lower-case words joined by hyphens, like my-board")
    folder = folder or os.path.join(os.path.dirname(__file__), kind + "s")
    path = os.path.join(folder, key.replace("-", "_") + ".py")
    if os.path.exists(path):
        raise FileExistsError(path)
    name = key.replace("-", " ").capitalize()
    text = (PART if kind == "part" else DESIGN).format(key=key, name=name, cls="".join(w.capitalize() for w in key.split("-")))
    with open(path, "w") as f:
        f.write(text)
    return path
