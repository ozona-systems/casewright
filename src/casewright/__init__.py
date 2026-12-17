"""casewright: parametric, checked, printable cases for boards and the boards that stack on them.

    import casewright
    casewright.build("homepod", out="out", copies=2)
"""
from . import checks as _checks
from . import export as _export
from . import registry
from .checks import Result
from .design import Design
from .parts.base import Feature, Part
from .stack import Stack

__version__ = "0.1.0"
__all__ = ["Design", "Feature", "Part", "Result", "Stack", "build", "check", "list_designs", "list_parts", "registry"]


def list_designs():
    """What can be built: [{key, title, summary, parameters, stack, ...}]."""
    return [cls().describe() for _, cls in sorted(registry.designs().items())]


def list_parts():
    """The hardware library: [{key, name, maker, kind, size, sources, unverified, ...}]."""
    return [p.describe() for _, p in sorted(registry.parts().items())]


def check(key, **params):
    """Run every check on a design. Returns {"ok": bool, "checks": [...]}."""
    d = registry.design(key, **params)
    res = _checks.run(d)
    return {"design": d.describe(), "ok": all(r.ok for r in res), "checks": [r.as_dict() for r in res]}


def build(key, out="out", copies=1, bed=256.0, stl=True, force=False, **params):
    """Check a design and write its print files. Nothing is written when a check fails, unless force is set.

    Returns {"ok", "design", "checks", "files": {"plate", "stl", ...}, "caveats"}."""
    d = registry.design(key, **params)
    res = _checks.run(d)
    ok = all(r.ok for r in res)
    report = {"design": d.describe(), "ok": ok, "checks": [r.as_dict() for r in res], "files": None,
              "caveats": list(d.stack.describe()["unverified"]) if d.stack else []}
    if not d.is_default:
        report["caveats"].append("Parameters differ from the defaults; only the defaults have been test-fitted.")
    if ok or force:
        report["files"] = _export.write(d, out, copies=copies, bed=bed, stl=stl)
    return report
