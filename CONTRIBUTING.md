# Contributing

New parts and designs are welcome. Pick whichever way suits you.

## In a browser, no code

Open an issue with the **New part** form and fill in the dimensions from the maker's drawing. Someone, or an agent, turns it into a part.

## In a browser, with code

Open the repository in a Codespace (Code > Codespaces). It comes with everything installed. Then follow the command-line steps.

## On the command line

```
pip install -e ".[dev]"
casewright new part my-board        # or: casewright new design my-case
casewright check my-case
./kami test
```

Files in `parts/` and `designs/` are picked up by being there; nothing to register. Details: [adding a part](docs/adding-a-part.md), [adding a design](docs/adding-a-design.md).

## With an agent

Point it at [AGENTS.md](AGENTS.md). It has the same steps with machine-readable output.

## Pull requests

Say where each dimension comes from, and whether the design has been printed, on what printer and in what material. A photo helps. One part or one design per pull request.
