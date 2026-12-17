"""Finding parts and designs.

Anything in casewright/parts/ or casewright/designs/ is found by being there: a module's PART, and every
Design subclass with a key. Other packages add theirs through the entry-point groups "casewright.parts"
and "casewright.designs"."""
import importlib
import pkgutil
from importlib.metadata import entry_points


def _modules(package):
    pkg = importlib.import_module(package)
    for info in pkgutil.iter_modules(pkg.__path__):
        if info.name != "base":
            yield importlib.import_module(f"{package}.{info.name}")


def parts():
    """{key: Part} for every part that can be found."""
    found = {m.PART.key: m.PART for m in _modules("casewright.parts") if hasattr(m, "PART")}
    found.update({ep.name: ep.load() for ep in entry_points(group="casewright.parts")})
    return found


def designs():
    """{key: Design subclass} for every design that can be found."""
    from .design import Design

    found = {}
    for m in _modules("casewright.designs"):
        for cls in vars(m).values():
            if isinstance(cls, type) and issubclass(cls, Design) and cls.key and cls.__module__ == m.__name__:
                found[cls.key] = cls
    found.update({ep.name: ep.load() for ep in entry_points(group="casewright.designs")})
    return found


def design(key, **params):
    found = designs()
    if key not in found:
        raise KeyError(f"no design named {key!r}; found: {sorted(found)}")
    return found[key](**params)
