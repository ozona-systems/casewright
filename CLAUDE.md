# casewright — read this first

Parametric, checked, printable cases. A Python library and command line; no UI, nothing deployed.

## The rules that matter most

1. **The process is `docs/process.md`.**
2. **Dimensions come from the maker's drawing**, linked in the part's `sources`. Anything measured or estimated goes in `unverified`.
3. **A design reads its dimensions from its stack.** No hardware numbers retyped inside a design.
4. **Tests for everything.** `./kami test` passes before a push, and `casewright check <design>` passes for every design touched.
5. **Typed commit subjects**: `fix:` · `feat:` · `feat!:` · `docs:` · `test:` · `chore:` · `ci:` · `refactor:` · `perf:`.
6. **Docs are short and plain**, written for an executive reader.

How to add hardware or a case: `docs/adding-a-part.md`, `docs/adding-a-design.md`.
