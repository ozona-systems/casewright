# How we work

- **Review:** a design is reviewed from its `casewright render` views and its check report. The pull request says whether it has been printed, on what printer and in what material.
- **Test:** `./kami test` runs the suite the way CI does.
- **Commit:** typed subjects (`feat(designs): ...`, `fix: ...`, `docs: ...`). One part or one design per pull request.
- **Release:** a version tag. Nothing is deployed.
- **Pictures:** CI draws the README pictures from the designs (`./kami images`) whenever the code changes. Do not edit them by hand.
