"""What a part is: a board, or a board that stacks on one (a display, HAT or shield).

A part's frame: x and y from one corner of its PCB outline, z = 0 at the underside of the PCB,
+z toward the component side. Boxes are (x0, x1, y0, y1, z0, z1) in that frame, in millimetres."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Feature:
    """A connector, card slot, button or similar.

    body    what the component itself occupies; a case must not touch it
    access  the space a case must leave open so it can be used: plug and cable, card, finger, light
    at      centre along the edge it sits on; designs place openings from this"""

    name: str
    label: str = ""
    at: float | None = None
    body: tuple | None = None
    access: tuple | None = None


@dataclass(frozen=True)
class Part:
    key: str
    name: str
    maker: str
    kind: str                      # "board" or "hat"
    size: tuple                    # PCB outline (x, y)
    thickness: float               # board: PCB thickness. hat: underside of its PCB to its top face
    holes: tuple                   # mounting hole centres (x, y)
    features: tuple = ()
    corner_radius: float = 0.0
    hole_d: float = 2.7            # mounting hole diameter
    pcb_thickness: float | None = None   # hats only, when the part is thicker than its PCB
    active: tuple | None = None    # displays only: lit area (x0, x1, y0, y1)
    sources: tuple = ()            # where each dimension comes from
    unverified: tuple = ()         # dimensions no published drawing gives; measured or estimated
    notes: str = ""

    def feature(self, name):
        for f in self.features:
            if f.name == name:
                return f
        raise KeyError(f"{self.key} has no feature named {name!r}")

    def describe(self):
        return {
            "key": self.key, "name": self.name, "maker": self.maker, "kind": self.kind, "size": list(self.size),
            "thickness": self.thickness, "holes": [list(h) for h in self.holes],
            "features": [f.name for f in self.features], "sources": list(self.sources), "unverified": list(self.unverified),
        }
