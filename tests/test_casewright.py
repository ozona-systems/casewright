import json

import pytest

import casewright
from casewright import checks, registry
from casewright.cli import main

DESIGNS = {"homepod": {"front": 34.34, "rear": 45.03}, "slab": {"front": 26.81, "rear": 30.12},
           "pi5-case": {"lid": 34.12, "base": 17.42}}   # cm3


def test_library_is_found():
    assert set(DESIGNS) <= set(registry.designs())
    assert {"raspberry-pi-5", "hyperpixel4-square"} <= set(registry.parts())


def test_hat_lines_up_on_the_mounting_holes():
    s = registry.design("homepod").stack
    assert s.offset == pytest.approx((-0.5, -25.0))        # 0.5 past the card end, 25.0 past the HDMI edge, 3.0 past the header edge
    assert s.hat_rect == pytest.approx((-0.5, 83.5, -25.0, 59.0))
    assert (s.top, s.top_max) == pytest.approx((22.0, 22.8))


@pytest.mark.parametrize("key", DESIGNS)
def test_design_passes_every_check(key):
    d = registry.design(key)
    failed = [r for r in checks.run(d) if not r.ok]
    assert not failed, failed
    for name, cm3 in DESIGNS[key].items():
        assert d.parts()[name].volume() / 1000 == pytest.approx(cm3, abs=0.06)


def test_a_blocked_port_fails():
    from casewright.geom import box

    d = registry.design("slab")
    d._parts = {**d.parts(), "front": d.parts()["front"] + box(86, 90, 24, 34, 3, 12)}   # plastic across the USB 3 opening
    failed = [r.name for r in checks.run(d) if not r.ok]
    assert "Open: USB 3 stack" in failed


def test_build_writes_a_plate_that_fits(tmp_path):
    r = casewright.build("homepod", out=str(tmp_path), copies=2)
    assert r["ok"] and r["files"]["objects"] == 4 and r["files"]["fits_bed"]
    assert (tmp_path / "homepod_x2.3mf").stat().st_size > 100_000
    assert any("calipers" in c for c in r["caveats"])


def test_the_mark_is_optional():
    for key in DESIGNS:
        plain = registry.design(key, mark=0.0)
        assert not [r for r in checks.run(plain) if not r.ok]
        assert sum(m.volume() for m in plain.parts().values()) != pytest.approx(sum(m.volume() for m in registry.design(key).parts().values()), abs=1)


@pytest.mark.parametrize("key", DESIGNS)
def test_pictures_are_not_mirrored(key):
    import numpy as np

    d = registry.design(key)
    for name in ("show_pose", "show_rear_pose"):
        assert np.linalg.det(np.asarray(getattr(d, name, np.eye(3)), float)) == pytest.approx(1)


def test_parameters():
    with pytest.raises(TypeError):
        registry.design("homepod", colour=1)
    assert not registry.design("homepod", lean=15.0).is_default


def test_cli_json(capsys):
    assert main(["--json", "list"]) == 0
    assert {d["key"] for d in json.loads(capsys.readouterr().out)} >= set(DESIGNS)


def test_documented_example_design():
    from example_tray import Tray

    failed = [r for r in checks.run(Tray()) if not r.ok]
    assert not failed, failed


def test_new_part_and_design_start_from_templates(tmp_path):
    import importlib.util

    from casewright import scaffold

    for kind, key in (("part", "my-board"), ("design", "my-case")):
        path = scaffold.new(kind, key, folder=str(tmp_path))
        compile(open(path).read(), path, "exec")
    with pytest.raises(ValueError):
        scaffold.new("part", "My Board", folder=str(tmp_path))


def test_readme_links_go_somewhere():
    import re
    from pathlib import Path

    root = Path(__file__).parents[1]
    text = (root / "README.md").read_text()
    for to in re.findall(r"\]\(([^)#]+)[^)]*\)", text) + re.findall(r'(?:src|srcset|href)="([^"#]+)', text):
        drawn = re.fullmatch(r"docs/img/(.+)-(?:dark|light)\.svg", to)      # CI draws these after the push
        if drawn:
            assert drawn[1] in {"hero", "steps", "section", "ozona", *registry.designs()}, to
        else:
            assert to.startswith(("https://", "mailto:")) or (root / to).exists(), to
    for key in registry.designs():
        assert f"docs/img/{key}-dark.svg" in text, f"{key} isn't in the README"
