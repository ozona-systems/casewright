<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/hero-dark.svg">
    <img src="docs/img/hero-light.svg" width="100%" alt="casewright: printable cases for single-board computers, showing a case opening around a Raspberry Pi and its screen">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/ozona-systems/casewright/actions/workflows/test.yml"><img src="https://github.com/ozona-systems/casewright/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-21495a" alt="Python 3.11 or newer">
  <img src="https://img.shields.io/badge/output-3MF_and_STL-b85a4c" alt="Output: 3MF and STL">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2f6470" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#designs">Designs</a> ·
  <a href="#install">Install</a> ·
  <a href="#print-settings">Print settings</a> ·
  <a href="#command-line">Command line</a> ·
  <a href="#python">Python</a> ·
  <a href="#add-your-own">Add your own</a>
</p>

# casewright

Printable cases for single-board computers and the boards that stack on them, generated from code and checked before
anything is printed. Describe the hardware once, from the maker's drawing, and every case built on it gets its ports,
card slot, buttons and screen in the right place.

```sh
pip install git+https://github.com/ozona-systems/casewright
casewright build homepod
```

## Designs

### Home pod

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/homepod-dark.svg">
    <img src="docs/img/homepod-light.svg" width="100%" alt="Home pod from the front, from the back and taken apart">
  </picture>
</p>

A standing desk or bedside pod for a **Raspberry Pi 5 + HyperPixel 4.0 Square**. It leans back 12 degrees on a blunt
foot, with the ports on the rear shoulder. Two halves, no screws. `casewright build homepod`

### Slab

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/slab-dark.svg">
    <img src="docs/img/slab-light.svg" width="100%" alt="Slab from the front, from the back and taken apart">
  </picture>
</p>

The same shell lying flat for a **Raspberry Pi 5 + HyperPixel 4.0 Square**, rounded for the hand, on four low feet.
Two halves, no screws. `casewright build slab`

### Pi 5 case

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/pi5-case-dark.svg">
    <img src="docs/img/pi5-case-light.svg" width="100%" alt="Pi 5 case from the front, from the back and taken apart">
  </picture>
</p>

A pocketable case for a bare **Raspberry Pi 5**. The board sits on pinned posts and the lid holds it down, with vents
on top and both long sides. Lid and base, no screws, no supports. `casewright build pi5-case`

The Raspberry Pi 5 + HyperPixel shell has been refined over several rounds of real prints in ASA on a Bambu P1S.
Printed one? [Tell us how it fits](CONTRIBUTING.md).

Each case carries the kami flower, our mark, debossed 0.5 mm. Build with `--set mark=0` to leave it off.

## Install

```sh
pip install git+https://github.com/ozona-systems/casewright
```

Python 3.11 or newer. No CAD program needed.

## Print settings

| | |
|---|---|
| Material | ASA or PETG |
| Nozzle, layers | 0.4 mm, 0.2 mm |
| Walls, infill | 6 walls, 40% gyroid |
| Home pod and slab, rear half | Support under the top edge of the plug opening; 5 mm brim on the slab |

The parts load already turned the way they print.

## What the prints taught us

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/section-dark.svg">
    <img src="docs/img/section-light.svg" width="100%" alt="The slab cut through its USB jacks: the case stays clear of the space a plug needs">
  </picture>
</p>

- **Connectors need 1 mm all round.** At 0.4 mm the USB jacks held the halves apart and the corner cracked. `casewright check` now
  fails a Pi 5 design that leaves less.
- **One opening for a row of jacks.** The posts between them broke and got in the way.
- **A 0.15 mm lap prints as no gap.** The halves now have 0.25 mm, with short snap beads.
- **Thicken from the inside.** The slope behind the screen keeps its shape and is solid where it used to snap.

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
  ok    front: one watertight solid  (1 body, 34.3 cm3)
  ok    Clears the hardware at the tallest stack  (no contact)
  ok    Open: USB-C plug and cable  (clear)
  ok    Open: microSD card path  (clear)
  ok    Front half slides straight on  (touches nothing until the last 2 mm, then the snap beads engage)
  ok    Stays put when the top of the screen is pressed  (tips at about 62 g; assembled mass about 184 g)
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

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/steps-dark.svg">
    <img src="docs/img/steps-light.svg" width="100%" alt="Parts go into a stack, a design is built around the stack, and the checks decide whether it can be printed">
  </picture>
</p>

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

<a href="https://ozona.systems">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/ozona-dark.svg">
    <img src="docs/img/ozona-light.svg" width="272" alt="Ozona Systems">
  </picture>
</a>

casewright is built and maintained by [Ozona Systems](https://ozona.systems), a software and hardware research and
development group in Austin, Texas. We use it to make the enclosures for Homebase and Outspan hardware, our apps for
the home and the road. Questions: [kyle@ozona.systems](mailto:kyle@ozona.systems).

Raspberry Pi is a trademark of Raspberry Pi Ltd. HyperPixel is a product of Pimoroni Ltd. This project isn't
affiliated with or endorsed by either.

MIT licensed.
