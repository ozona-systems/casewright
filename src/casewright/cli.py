"""casewright list | parts | info | check | build | render | new"""
import argparse
import json
import sys

import casewright


def _params(pairs):
    out = {}
    for p in pairs or []:
        k, _, v = p.partition("=")
        out[k] = float(v)
    return out


def _print_checks(report):
    for c in report["checks"]:
        print(f"  {'ok  ' if c['ok'] else 'FAIL'}  {c['name']}" + (f"  ({c['detail']})" if c["detail"] else ""))
    for c in report.get("caveats", []):
        print(f"  note  {c}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="casewright", description="Parametric, checked, printable cases.")
    ap.add_argument("--json", action="store_true", help="print machine-readable output")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="designs that can be built")
    sub.add_parser("parts", help="boards and hats in the library")
    for name, text in (("info", "describe a design"), ("check", "run every check on a design"),
                       ("build", "check a design and write its print files"), ("render", "draw a design as PNGs")):
        p = sub.add_parser(name, help=text)
        p.add_argument("design")
        p.add_argument("--set", action="append", metavar="NAME=VALUE", help="change a parameter")
        if name in ("build", "render"):
            p.add_argument("-o", "--out", default="out")
        if name == "build":
            p.add_argument("--copies", type=int, default=1)
            p.add_argument("--bed", type=float, default=256.0, help="bed size in mm")
            p.add_argument("--no-stl", action="store_true")
            p.add_argument("--force", action="store_true", help="write files even when a check fails")
    p = sub.add_parser("new", help="start a new part or design from a template")
    p.add_argument("kind", choices=("part", "design"))
    p.add_argument("key", help="lower-case words joined by hyphens, like my-board")
    a = ap.parse_args(argv)

    if a.cmd == "list":
        r = casewright.list_designs()
        if not a.json:
            for d in r:
                print(f"{d['key']:10s} {d['title']}: {d['summary']}")
    elif a.cmd == "parts":
        r = casewright.list_parts()
        if not a.json:
            for p in r:
                print(f"{p['key']:20s} {p['kind']:6s} {p['name']} ({p['maker']}), {p['size'][0]:g} x {p['size'][1]:g} mm")
    elif a.cmd == "info":
        r = casewright.registry.design(a.design, **_params(a.set)).describe()
        if not a.json:
            print(json.dumps(r, indent=2))
    elif a.cmd == "check":
        r = casewright.check(a.design, **_params(a.set))
        if not a.json:
            _print_checks(r)
    elif a.cmd == "build":
        r = casewright.build(a.design, out=a.out, copies=a.copies, bed=a.bed, stl=not a.no_stl, force=a.force, **_params(a.set))
        if not a.json:
            _print_checks(r)
            if r["files"]:
                f = r["files"]
                print(f"wrote {f['plate']} ({f['objects']} objects, {f['plate_size'][0]:.0f} x {f['plate_size'][1]:.0f} mm)"
                      + ("" if f["fits_bed"] else "  DOES NOT FIT THE BED"))
            else:
                print("nothing written: fix the failed checks, or pass --force")
    elif a.cmd == "render":
        from casewright import render
        r = {"images": render.views(casewright.registry.design(a.design, **_params(a.set)), a.out)}
        if not a.json:
            print("\n".join(r["images"]))
    elif a.cmd == "new":
        from casewright import scaffold
        path = scaffold.new(a.kind, a.key)
        r = {"file": path, "next": f"edit it, then: casewright {'parts' if a.kind == 'part' else 'check ' + a.key}"}
        if not a.json:
            print(f"wrote {path}\n{r['next']}")
    if a.json:
        print(json.dumps(r, indent=2))
    return 0 if (not isinstance(r, dict) or r.get("ok", True)) else 1


if __name__ == "__main__":
    sys.exit(main())
