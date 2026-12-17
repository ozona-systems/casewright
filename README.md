# casewright

Printable cases for single-board computers and the boards that stack on them, generated from code and checked before anything is printed.

A case here is three things kept apart:

- **Parts**: the hardware, as dimensions taken from the makers' drawings. A Raspberry Pi 5, a HyperPixel display, and whatever gets added next.
- **A stack**: which parts are mounted together and how far apart.
- **A design**: the plastic. It reads its dimensions from the stack, so the same design follows the hardware.

Every build is checked: the parts are solid, nothing touches the hardware, every plug, card and button has a clear path, and the pieces can be assembled. Files are only written when the checks pass.

## Use

```
pip install casewright            # or, from a clone: pip install -e ".[dev]"

casewright list                   # designs
casewright parts                  # hardware library
casewright check homepod          # run the checks
casewright build homepod --copies 2 -o out     # out/homepod_x2.3mf, plus one STL per part
casewright render slab -o out     # PNG views (needs pillow)
```

The 3MF opens in Bambu Studio, OrcaSlicer or PrusaSlicer with the parts already turned the way they print.

From Python, or from another tool:

```python
import casewright

report = casewright.build("homepod", out="out", copies=2)
report["ok"]               # every check passed
report["checks"]           # [{"name", "ok", "detail"}, ...]
report["files"]["plate"]   # out/homepod_x2.3mf
report["caveats"]          # dimensions no drawing publishes; measure these before printing
```

Every command takes `--json` and prints the same report.

## What is in it

| Design | For | Notes |
| --- | --- | --- |
| `homepod` | Raspberry Pi 5 + HyperPixel 4.0 Square | Standing desk or bedside pod. Two halves, no screws, no supports. |
| `slab` | Raspberry Pi 5 + HyperPixel 4.0 Square | The same shell lying flat, rounded for the hand. |

| Part | Kind | Dimensions from |
| --- | --- | --- |
| `raspberry-pi-5` | board | Raspberry Pi's mechanical drawing |
| `hyperpixel4-square` | display | Pimoroni's mechanical drawing |

Both designs are new and have not been test-printed yet. The one dimension no drawing gives is the standoff length under the display (16.0 mm assumed, 22.0 mm from the underside of the Pi to the glass). The case allows 0.8 mm over that. Measure yours.

## Add your own

- [Add a part](docs/adding-a-part.md): a board, HAT, shield or display.
- [Add a design](docs/adding-a-design.md): a case for a stack, with a worked example.

Parts and designs are found through Python entry points. They can live in this repository or in a package of your own; once installed, `casewright list` shows them either way.

## Layout

```
src/casewright/
  parts/       hardware, one file per part
  stack.py     a board with a hat over it
  designs/     cases
  design.py    what a design must provide
  checks.py    the checks every design goes through
  features.py  shared pieces: snap beads, eased openings, vent slots
  geom.py      solid-modelling helpers on manifold3d
  export.py    STL and 3MF
  render.py    PNG views
tests/         run with ./kami test
```

MIT licence.
