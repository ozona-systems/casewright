"""Parts and designs are found through entry points, so any installed package can add them."""
from importlib.metadata import entry_points


def _load(group):
    return {ep.name: ep.load() for ep in entry_points(group=group)}


def designs():
    """{key: Design subclass} for every installed design."""
    return _load("casewright.designs")


def parts():
    """{key: Part} for every installed part."""
    return _load("casewright.parts")


def design(key, **params):
    found = designs()
    if key not in found:
        raise KeyError(f"no design named {key!r}; installed: {sorted(found)}")
    return found[key](**params)
