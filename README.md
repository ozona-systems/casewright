# casewright

Printable cases for single-board computers and the boards that stack on them, generated from code and checked before
anything is printed. Describe the hardware once, from the maker's drawing, and every case built on it gets its ports,
card slot, buttons and screen in the right place.

<p align="center">
  <img src="docs/img/homepod_front.png" width="49%" alt="Home pod: a Raspberry Pi 5 and square display in a standing two-part case">
  <img src="docs/img/slab_front.png" width="49%" alt="Slab: the same hardware in a flat hand-held case">
</p>

> **Status: early.** The designs here pass every check but have not been test-printed yet. Print one and tell us
> how it fits.

## Designs

| | Design | For | How it prints |
|---|---|---|---|
| <img src="docs/img/homepod_rear.png" width="220" alt="Home pod, rear"> | **`homepod`** Standing desk or bedside pod. Leans back 12 degrees on a blunt foot, ports on the rear shoulder. | Raspberry Pi 5 + HyperPixel 4.0 Square | Two halves, no screws, no supports |
| <img src="docs/img/slab_rear.png" width="220" alt="Slab, underside"> | **`slab`** The same shell lying flat, rounded for the hand, on four low feet. | Raspberry Pi 5 + HyperPixel 4.0 Square | Two halves, no screws, no supports; brim on the rear half |
| <img src="docs/img/pi5-case_front.png" width="220" alt="Pi 5 case"> | **`pi5-case`** Pocketable case for a bare Pi 5. The board sits on pinned posts; the lid holds it down. Vents on top and both long sides. | Raspberry Pi 5 | Lid and base, no screws, no supports |

Each carries the kami flower, our mark, debossed 0.5 mm. Build with `--set mark=0` to leave it off.

<p align="center">
  <img src="docs/img/homepod_exploded.png" width="49%" alt="Home pod, exploded: front half, hardware, rear half">
  <img src="docs/img/slab_exploded.png" width="49%" alt="Slab, exploded">
</p>

These pictures are drawn from the designs on every change, so they always match the files you print.

## Install

```sh
pip install casewright
```

Python 3.11 or newer. No CAD program needed.

## Command line

```sh
casewright list                                # designs
casewright parts                               # hardware library
casewright check homepod                       # run the checks
casewright build homepod --copies 2 -o out     # out/homepod_x2.3mf, plus one STL per part
casewright render slab -o out                  # PNG views
```

The 3MF opens in Bambu Studio, OrcaSlicer or PrusaSlicer with the parts already turned the way they print.

```
$ casewright check homepod
  ok    front: one watertight solid  (1 body, 32.6 cm3)
  ok    Clears the hardware at the tallest stack  (no contact)
  ok    Open: USB-C plug and cable  (clear)
  ok    Open: microSD card path  (clear)
  ok    Front half slides straight on  (touches nothing until the last 2 mm, then the snap beads engage)
  ok    Stays put when the top of the screen is pressed  (tips at about 61 g; assembled mass about 180 g)
  ...
```

## Python

```python
import casewright

report = casewright.build("homepod", out="out", copies=2)
report["ok"]               # every check passed
report["checks"]           # [{"name", "ok", "detail"}, ...]
report["files"]["plate"]   # out/homepod_x2.3mf
report["caveats"]          # dimensions no drawing publishes; measure these before printing
```

Every command takes `--json` and prints the same report, so an agent or another tool can drive it.

## How it works

```mermaid
flowchart LR
  P["Parts<br>dimensions from the makers' drawings"] --> S["Stack<br>what is mounted on what"]
  S --> D["Design<br>the plastic"]
  D --> C{"Checks"}
  C -->|pass| F["3MF and STL"]
  C -->|fail| R["What is blocked or touching"]
```

- **Parts** are data: outline, mounting holes, and for each connector the space it takes and the space that must stay
  open to use it. No geometry code.
- **A stack** lines a hat up on its board by the mounting holes and sets the gap between them.
- **A design** reads its dimensions from the stack, so it follows the hardware.
- **Checks** run on every build: each part is one solid, nothing touches the hardware, every plug, card and button
  has a clear path, and the pieces can be put together. Files are written only when they pass.

| Part | Kind | Dimensions from |
|---|---|---|
| `raspberry-pi-5` | board | Raspberry Pi's mechanical drawing |
| `hyperpixel4-square` | display | Pimoroni's mechanical drawing |

The one dimension no drawing gives is the standoff length under the display: 16.0 mm assumed, 22.0 mm from the
underside of the Pi to the glass. The case allows 0.8 mm over that. Measure yours.

## Add your own

```sh
casewright new part my-board      # a blank part to fill in from the maker's drawing
casewright new design my-case     # a working tray to start from
```

A file in `parts/` or `designs/` is found by being there. [Adding a part](docs/adding-a-part.md) and
[adding a design](docs/adding-a-design.md) cover the rest. A package of your own can add more through the
`casewright.parts` and `casewright.designs` entry points.

## Contributing

New boards, HATs, shields, displays and cases are all welcome, and so are fit reports from anything you print.

- **No code:** open an issue with the "New part" form and fill in the dimensions.
- **In a browser:** open the repository in a Codespace; everything is installed.
- **Command line:** see [CONTRIBUTING.md](CONTRIBUTING.md).
- **With an agent:** point it at [AGENTS.md](AGENTS.md).

## About

casewright is built and maintained by [Ozona Systems](https://ozona.systems), a software and hardware research and
development group in Austin, Texas. We use it to make the enclosures for Homebase and Outspan hardware, our apps for
the home and the road.

Raspberry Pi is a trademark of Raspberry Pi Ltd. HyperPixel is a product of Pimoroni Ltd. This project isn't
affiliated with or endorsed by either.

MIT licensed.
