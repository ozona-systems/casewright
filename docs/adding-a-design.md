# Add a design

A design is a class that returns solids. Geometry is built with [manifold3d](https://github.com/elalish/manifold); `casewright.geom` and `casewright.features` hold the helpers the existing designs use.

`casewright new design my-case` writes a working one to start from.

## A complete example

A drop-in tray for a bare Raspberry Pi 5. This file is `tests/example_tray.py` and runs in the test suite.

```python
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
        posts = [Manifold.cylinder(lift + 0.1, 3.0, 3.0, 32).translate([hx, hy, -lift - 0.1])
                 for hx, hy in self.stack.board.holes]
        tray = union([tray] + posts)
        return {"tray": tray - union(self.stack.corridors().values())}
```

The last line opens the rim wherever a plug or card needs to pass: `stack.corridors()` is every `access` box of the hardware.

## What a design provides

| | |
| --- | --- |
| `stack` | The hardware: `Stack(board)` or `Stack(board, hat, gap=...)`. Read dimensions from it; do not retype them. |
| `defaults` | Parameters a caller may change, set to the values you have checked. |
| `make()` | `{part name: solid}`, modelled as assembled, in the board's frame. |
| `print_pose(name, solid)` | Turns a part the way it prints. Optional. |
| `checks()` | Checks of your own, as `Result(name, ok, detail)`. Optional. |

## What gets checked for you

- Each part is one watertight solid.
- Parts do not overlap each other.
- Nothing touches the hardware, at the nominal stack height and at the tallest.
- Every access corridor is completely open.
- Each part has a flat face on the bed. Bridges and slopes past 45 degrees are reported.

Add your own for anything the design relies on: that a snap engages, that a board can be put in, that a lid can go on. The shell in `designs/pi_square_shell.py` sweeps its front half along the assembly path and fails if it touches anything before the snaps.

## Rules

1. Model the fit, not the outline. Clearances come from the stack, including its tolerance.
2. No supports. Say how each part prints in `print_notes`.
3. A design that has not been printed says so in the README table.
4. Run `casewright check <key>`. A file in `designs/` is found by being there. A design kept in another package is registered under the `casewright.designs` entry-point group.
