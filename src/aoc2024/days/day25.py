"""Day 25: Code Chronicle. Schematics become bit masks: a key fits a lock when they share no bit."""

import random
from dataclasses import dataclass

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span, Token
from ..engine.trace import Tracer

WIDTH, HEIGHT = 5, 7


@dataclass(frozen=True, slots=True)
class Schematic:
    mask: int
    """Bit row * WIDTH + col is set where the schematic has a #."""
    heights: str
    span: Span
    columns: tuple[tuple[Span, ...], ...]
    """The # characters of each column, ready to show when that column clashes."""


def read(rows: list[Token[str]]) -> Schematic:
    mask = 0
    columns: list[list[Span]] = [[] for _ in range(WIDTH)]
    for r, row in enumerate(rows):
        for c, char in enumerate(row.value):
            if char == "#":
                mask |= 1 << (r * WIDTH + c)
                start = row.span.start + c
                columns[c].append(Span(start, start + 1))
    heights = ",".join(str(len(column) - 1) for column in columns)
    span = Span(rows[0].span.start, rows[-1].span.end)
    return Schematic(mask, heights, span, tuple(map(tuple, columns)))


def blocks(source: Source) -> list[list[Token[str]]]:
    """Runs of non-empty lines."""
    out: list[list[Token[str]]] = [[]]
    for line in source.lines():
        if line.value:
            out[-1].append(line)
        elif out[-1]:
            out.append([])
    return [block for block in out if block]


def fitting(source: Source, t: Tracer) -> int:
    locks: list[Schematic] = []
    keys: list[Schematic] = []
    for rows in blocks(source):
        schematic = read(rows)
        t.at("measure", schematic.span, heights=schematic.heights)
        # Locks hang from a full top row, keys stand on a full bottom row.
        is_lock = rows[0].value == "#" * WIDTH
        t.at("top", rows[0].span)
        if is_lock:
            locks.append(schematic)
            t.at("lock", schematic.span, locks=len(locks))
        else:
            keys.append(schematic)
            t.at("key", schematic.span, keys=len(keys))
    count = 0
    for lock in locks:
        for key in keys:
            # Pins and teeth fill their columns from opposite ends: they fit exactly when no
            # cell is filled in both.
            overlap = lock.mask & key.mask
            t.at("fit", lock.span, key.span, lock=lock.heights, key=key.heights)
            if overlap:
                # Show the first column where they meet; one is enough to reject the pair.
                column = ((overlap & -overlap).bit_length() - 1) % WIDTH
                spans = lock.columns[column] + key.columns[column]
                t.at("clash", *spans, column=column, fits=count)
            else:
                count += 1
                t.at("count", lock.span, key.span, fits=count)
    t.at("answer", fits=count)
    return count


PART1 = Part(
    "Count the lock and key pairs whose pins and teeth never fill the same cell.",
    Flow(
        (
            Loop(
                "schematics",
                "For each schematic",
                (
                    Step("measure", "Read its cells into a bit mask"),
                    Branch(
                        "top",
                        "Is the top row filled?",
                        yes=(Step("lock", "File it as a lock"),),
                        no=(Step("key", "File it as a key"),),
                    ),
                ),
            ),
            Loop(
                "locks",
                "For each lock",
                (
                    Loop(
                        "keys",
                        "For each key",
                        (
                            Branch(
                                "fit",
                                "Do their masks share no cell?",
                                yes=(Step("count", "Count the pair"),),
                                no=(Step("clash", "Pin meets tooth: skip"),),
                            ),
                        ),
                    ),
                ),
            ),
            end("answer", "Pairs that fit"),
        )
    ),
    fitting,
)


def drawing(heights: list[int], lock: bool) -> list[str]:
    """Rows of a schematic: a full row at one end, columns of the given heights from it."""
    rows: list[str] = []
    for r in range(HEIGHT):
        depth = r if lock else HEIGHT - 1 - r  # distance from the full row
        rows.append("".join("#" if depth <= h else "." for h in heights))
    return rows


def sample(seed: int = 25, schematics: int = 7) -> str:
    """A few locks and keys of random column heights, separated by blank lines."""
    rng = random.Random(seed)
    parts: list[str] = []
    for i in range(schematics):
        heights = [rng.randint(0, 4) for _ in range(WIDTH)]
        parts.append("\n".join(drawing(heights, lock=i % 2 == 0)))
    return "\n\n".join(parts) + "\n"


DAY = Day(25, "Code Chronicle", (PART1,), sample)
