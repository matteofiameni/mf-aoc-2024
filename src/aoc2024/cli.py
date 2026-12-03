"""Command line host: `aoc solve <day>` prints the answers, `aoc show <day>` opens the dashboard."""

import argparse
import sys
from pathlib import Path

from .days import DAYS
from .engine.day import solve


def _input(day: int, path: str | None, sample: bool) -> tuple[str, str]:
    if sample:
        return DAYS[day].sample(), "generated sample"
    file = Path(path or f"input/{day:02d}.txt")
    if not file.exists():
        sys.exit(f"{file} not found. Save your input there, or pass --sample.")
    return file.read_text(), str(file)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="aoc", description="Advent of Code 2024")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("solve", "print the answers"), ("show", "open the dashboard")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("day", type=int, choices=sorted(DAYS))
        command.add_argument("--input", help="input file, input/NN.txt by default")
        command.add_argument("--sample", action="store_true", help="use a generated input")
        if name == "show":
            command.add_argument("--part", type=int, choices=(1, 2), default=1)
    args = parser.parse_args(argv)
    if args.command == "show" and args.part > len(DAYS[args.day].parts):
        parser.error(f"day {args.day} has only one part")
    text, origin = _input(args.day, args.input, args.sample)
    if args.command == "solve":
        for number, part in enumerate(DAYS[args.day].parts, 1):
            run = solve(part, text)
            print(f"Part {number}: {run.answer}  ({run.seconds * 1000:.2f} ms)")
        return
    from .tui.app import Dashboard  # noqa: PLC0415  Textual loads only for the dashboard.

    Dashboard(DAYS[args.day], text, origin, args.part).run()
