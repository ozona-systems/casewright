"""What a design is. Subclass Design, say which stack it fits, and return the printable parts."""
from .geom import on_bed


class Design:
    key = ""             # short name used on the command line
    title = ""
    summary = ""
    stack = None         # the hardware it is built around (casewright.stack.Stack)
    material = ""
    print_notes = ""
    defaults = {}        # parameters a caller may change, with the values that have been checked
    show_pose = ((1, 0, 0), (0, 1, 0), (0, 0, 1))   # how it sits in use, for renders (3 x 3 rotation)
    show_front, show_rear, show_exploded = (-60, 30), (120, 25), (-60, 20)   # camera (azimuth, elevation)

    def __init__(self, **params):
        unknown = set(params) - set(self.defaults)
        if unknown:
            raise TypeError(f"{self.key} has no parameter {sorted(unknown)}; it takes {sorted(self.defaults)}")
        self.params = {**self.defaults, **params}
        self._parts = None

    # --- a design implements these ---
    def make(self):
        """Return {part name: Manifold} in the board's frame, as assembled."""
        raise NotImplementedError

    def print_pose(self, name, m):
        """Turn a part the way it prints. The default leaves it as modelled."""
        return m

    def checks(self):
        """Extra checks of this design's own: a list of casewright.checks.Result."""
        return []

    # --- provided ---
    def parts(self):
        if self._parts is None:
            self._parts = self.make()
        return self._parts

    def printable(self):
        """Parts turned to print and resting on the bed."""
        return {n: on_bed(self.print_pose(n, m)) for n, m in self.parts().items()}

    @property
    def is_default(self):
        return self.params == self.defaults

    def describe(self):
        return {
            "key": self.key, "title": self.title, "summary": self.summary, "material": self.material,
            "print_notes": self.print_notes, "parameters": dict(self.params), "defaults": dict(self.defaults),
            "stack": self.stack.describe() if self.stack else None,
        }
