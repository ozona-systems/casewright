# For agents

casewright turns hardware dimensions into checked, printable cases. Everything you need is a command with `--json`.

## Setup

```
pip install -e ".[dev]"
```

## Add a part (a board, HAT, shield or display)

1. `casewright new part <key>` writes `src/casewright/parts/<key>.py`.
2. Fill it in from the maker's mechanical drawing. Link the drawing in `sources`. Put anything measured or estimated in `unverified`. Never guess a dimension silently.
3. `casewright --json parts` must list it.
4. Add a test in `tests/` that pins its mounting holes.

Format and frame: `docs/adding-a-part.md`.

## Add a design (a case)

1. `casewright new design <key>` writes `src/casewright/designs/<key>.py`, a working tray to start from.
2. Read every hardware dimension from `self.stack`. Do not retype them.
3. `casewright --json check <key>` until `"ok": true`. Each failed check names what is blocked or touching.
4. `casewright render <key> -o out` and look at the PNGs.
5. Add the design to the table in `README.md`, marked as not yet printed.

Contract and helpers: `docs/adding-a-design.md`, `src/casewright/geom.py`, `src/casewright/features.py`.

## Before you open a pull request

- `./kami test` passes.
- Leave `docs/img/` alone. CI redraws it from the designs.
- The pull request says where each dimension came from and whether anything was printed.
- One part or one design per pull request. Typed commit subject: `feat(parts): ...`, `feat(designs): ...`, `fix: ...`.

## Do not

- Loosen or delete a check to make a design pass.
- Change an existing part's dimensions without a source.
- Claim a design fits or prints. Only a person who printed it can.
