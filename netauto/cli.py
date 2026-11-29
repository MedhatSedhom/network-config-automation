"""Command line entry point: netauto render | check | diff."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .compliance import check_config, load_rules
from .diff import config_diff, has_drift
from .inventory import InventoryError, load_inventory
from .render import render_all, render_device


def cmd_render(args: argparse.Namespace) -> int:
    data = load_inventory(args.inventory)
    for path in render_all(data, args.out):
        print(f"rendered {path}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    data = load_inventory(args.inventory)
    rules = load_rules(args.rules)
    total = 0
    for dev in data["devices"]:
        findings = check_config(dev["hostname"], render_device(data, dev), rules, dev["role"])
        status = "PASS" if not findings else "FAIL"
        print(f"{status} {dev['hostname']}")
        for f in findings:
            print(f"  {f}")
        total += len(findings)
    print(f"\n{total} finding(s)")
    return 1 if total else 0


def cmd_diff(args: argparse.Namespace) -> int:
    data = load_inventory(args.inventory)
    drifted = 0
    for dev in data["devices"]:
        running_path = Path(args.running) / f"{dev['hostname']}.cfg"
        if not running_path.exists():
            print(f"SKIP {dev['hostname']}: no running config at {running_path}")
            continue
        running = running_path.read_text(encoding="utf-8")
        intended = render_device(data, dev)
        if has_drift(running, intended):
            drifted += 1
            print(f"DRIFT {dev['hostname']}")
            print(config_diff(running, intended, dev["hostname"]))
        else:
            print(f"OK    {dev['hostname']}")
    return 2 if drifted and args.fail_on_drift else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="netauto", description="Render, validate and diff network configs.")
    p.add_argument("-i", "--inventory", default="inventory/devices.yml")
    sub = p.add_subparsers(dest="command", required=True)

    r = sub.add_parser("render", help="render configs from templates")
    r.add_argument("-o", "--out", default="build")
    r.set_defaults(func=cmd_render)

    c = sub.add_parser("check", help="run compliance rules")
    c.add_argument("-r", "--rules", default="inventory/compliance.yml")
    c.set_defaults(func=cmd_check)

    d = sub.add_parser("diff", help="diff intended vs running configs")
    d.add_argument("--running", default="running")
    d.add_argument("--fail-on-drift", action="store_true")
    d.set_defaults(func=cmd_diff)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except InventoryError as exc:
        print(f"inventory error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
