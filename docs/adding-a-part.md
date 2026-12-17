# Add a part

A part is one file in `src/casewright/parts/` that states dimensions. No geometry code. `casewright new part my-board` writes a blank one.

## Frame

- x and y start at one corner of the PCB outline.
- z is 0 at the underside of the PCB. The component side is +z.
- A box is `(x0, x1, y0, y1, z0, z1)` in millimetres.

For a hat, use the same x and y directions as the board it mounts on. Its position on the board is worked out by lining up the mounting holes, so the holes must be right.

## What to state

```python
from .base import Feature, Part

T = 1.6   # PCB thickness

PART = Part(
    key="my-board",
    name="My Board",
    maker="Someone",
    kind="board",                       # or "hat"
    size=(85.0, 56.0),
    thickness=T,
    corner_radius=3.0,
    holes=((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)),
    features=(
        Feature("usbc", "USB-C plug and cable", at=11.2,
                body=(6.7, 15.7, -1.0, 6.4, T, T + 3.2),
                access=(5.0, 17.4, -60, -0.4, T - 1.65, T + 4.85)),
    ),
    sources=("https://link-to-the-mechanical-drawing",),
    unverified=("Anything measured or estimated, not published.",),
)
```

For each connector, slot, button or light:

- `body` is the component itself. A case must not touch it.
- `access` is the space that must stay open to use it: the plug and the first stretch of cable, the card's path out, a finger, a light. Size it for the plug's moulded body, not the metal shell.
- `at` is its centre along the board edge. Designs place openings from it.

For a display, also give `active`, the lit area, as `(x0, x1, y0, y1)`.

## Rules

1. Take dimensions from the maker's drawing and link it in `sources`.
2. List anything you measured or estimated in `unverified`. It is shown to whoever builds a case on the part.
3. A file in `parts/` is found by being there. A part kept in another package is registered under the `casewright.parts` entry-point group.
4. Add a test that pins the numbers a case depends on: hole positions, and where a hat lands on its board.
