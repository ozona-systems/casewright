# Contributing

New parts and designs are welcome.

1. `pip install -e ".[dev]"`
2. Add the part or design: [docs/adding-a-part.md](docs/adding-a-part.md), [docs/adding-a-design.md](docs/adding-a-design.md).
3. `./kami test` must pass, and `casewright check <design>` must pass for every design you touch.
4. In the pull request, say where each dimension comes from, and whether the design has been printed and on what printer and material. A photo helps.

Commit subjects are typed: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.
