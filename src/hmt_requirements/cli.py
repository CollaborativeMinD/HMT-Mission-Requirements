"""Explicit local export boundary; the MCP server itself never writes files."""

import argparse
import sys
from importlib.resources import files
from pathlib import Path

from .codec import canonical, parse
from .contract import Contract
from .example import example
from .reports import report


def install(destination):
    destination.mkdir(parents=True, exist_ok=False)
    root = files("hmt_requirements").joinpath("data")
    (destination / "SKILL.md").write_text(root.joinpath("SKILL.md").read_text(encoding="utf-8"), encoding="utf-8")
    (destination / "references").mkdir()
    for ref in root.joinpath("references").iterdir():
        (destination / "references" / ref.name).write_text(ref.read_text(encoding="utf-8"), encoding="utf-8")


def export(contract, destination):
    bundle = report(contract)
    destination.mkdir(parents=True, exist_ok=False)
    for name, text in (("report.html", bundle["html"]), ("report.md", bundle["markdown"]),
                       ("assessment.json", canonical(bundle["assessment"])),
                       ("graph.json", canonical(bundle["assessment"]["graph"]))):
        (destination / name).write_text(text, encoding="utf-8")
    return 0 if bundle["assessment"]["plan_status"] == "STRUCTURALLY_COMPLETE" else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("schema")
    sub.add_parser("example")
    evaluate = sub.add_parser("evaluate")
    evaluate.add_argument("input", type=Path)
    evaluate.add_argument("--out", required=True, type=Path)
    skill = sub.add_parser("install-skill")
    skill.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "schema":
            print(canonical(Contract.model_json_schema()))
        elif args.command == "example":
            print(canonical(example()))
        elif args.command == "install-skill":
            install(args.destination)
        else:
            raw = args.input.read_text(encoding="utf-8-sig")
            contract = Contract.model_validate_json(canonical(parse(raw)))
            return export(contract, args.out)
        return 0
    except (ValueError, OSError, TypeError, RecursionError):
        print("INVALID_INPUT_OR_OUTPUT: no existing output is overwritten", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
