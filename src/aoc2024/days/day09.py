"""Day 9: Disk Fragmenter. A disk map compacted from the right, block by block or file by file."""

import heapq
import random
from dataclasses import dataclass

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer


@dataclass(slots=True)
class Run:
    """A stretch of blocks on the disk, and the digit of the map that described it."""

    pos: int
    size: int
    digit: Span


def layout(source: Source, t: Tracer) -> tuple[list[Run], list[Run]]:
    """Files (their index is their ID) and gaps, in disk order."""
    line = next(source.lines())
    files: list[Run] = []
    gaps: list[Run] = []
    pos = 0
    for i, char in enumerate(line.value):
        size = int(char)
        digit = Span(line.span.start + i, line.span.start + i + 1)
        if i % 2 == 0:
            files.append(Run(pos, size, digit))
            t.at("read", digit, file=len(files) - 1, size=size, disk=pos + size)
        else:
            gaps.append(Run(pos, size, digit))
            t.at("read", digit, gap=size, disk=pos + size)
        pos += size
    return files, gaps


def checksum(pieces: list[tuple[int, Run]], t: Tracer) -> int:
    total = 0
    for fid, run in pieces:
        # Sum of id * position over the run, in closed form.
        total += fid * (run.pos * run.size + run.size * (run.size - 1) // 2)
        t.at("add", run.digit, file=fid, at=run.pos, checksum=total)
    t.at("answer", checksum=total)
    return total


def blocks(source: Source, t: Tracer) -> int:
    files, gaps = layout(source, t)
    # Moving the last block into the first free one, again and again, is the same as
    # pouring the last file into the first gap until one of them runs out.
    pieces: list[tuple[int, Run]] = []
    fid, g = len(files) - 1, 0
    while fid >= 0:
        while g < len(gaps) and gaps[g].size == 0:
            g += 1
        if g == len(gaps) or gaps[g].pos >= files[fid].pos:
            break
        gap, file = gaps[g], files[fid]
        moved = min(gap.size, file.size)
        pieces.append((fid, Run(gap.pos, moved, file.digit)))
        gap.pos += moved
        gap.size -= moved
        file.size -= moved
        t.at("fill", file.digit, gap.digit, file=fid, moved=moved)
        t.at("whole", file.digit, left=file.size)
        if file.size == 0:
            fid -= 1
            t.at("next", file.digit, file=fid)
        else:
            t.at("spill", gap.digit, left=file.size)
    # Files that never moved, and the front part of the one cut short, stay where they are.
    pieces += [(i, files[i]) for i in range(fid + 1) if files[i].size]
    return checksum(pieces, t)


def whole_files(source: Source, t: Tracer) -> int:
    runs, gaps = layout(source, t)
    # One heap of gap positions per gap size: the leftmost gap that fits a file of size k
    # is the smallest head among the heaps for sizes k to 9.
    heaps: list[list[tuple[int, int]]] = [[] for _ in range(10)]
    for g, gap in enumerate(gaps):
        if gap.size:
            heapq.heappush(heaps[gap.size], (gap.pos, g))
    for fid in range(len(runs) - 1, -1, -1):
        file = runs[fid]
        heads = [(heaps[s][0], s) for s in range(file.size, 10) if heaps[s]]
        best = min(heads) if heads else None
        t.at("fits", file.digit, file=fid, size=file.size)
        if best is None or best[0][0] >= file.pos:
            t.at("stay", file.digit, at=file.pos)
            continue
        (pos, g), size = best
        heapq.heappop(heaps[size])
        file.pos = pos
        if size > file.size:
            heapq.heappush(heaps[size - file.size], (pos + file.size, g))
        t.at("move", file.digit, gaps[g].digit, at=pos)
    return checksum(list(enumerate(runs)), t)


READ = Loop("digits", "For each digit of the map", (Step("read", "Lay out a file or a gap"),))
SUM = Loop("sum", "For each file piece", (Step("add", "Add ID × position to the checksum"),))

PART1 = Part(
    "Move file blocks one at a time from the end into the leftmost free block, then checksum.",
    Flow(
        (
            READ,
            Loop(
                "compact",
                "While a gap lies before the last file",
                (
                    Step("fill", "Pour the last file into the gap"),
                    Branch(
                        "whole",
                        "Did all of the file move?",
                        yes=(Step("next", "Go on to the file before it"),),
                        no=(Step("spill", "Gap full: go on to the next gap"),),
                    ),
                ),
            ),
            SUM,
            end("answer", "Checksum"),
        )
    ),
    blocks,
)

PART2 = Part(
    "Move whole files, highest ID first, into the leftmost gap that fits them, then checksum.",
    Flow(
        (
            READ,
            Loop(
                "files",
                "For each file, highest ID first",
                (
                    Branch(
                        "fits",
                        "Is a gap to its left big enough?",
                        yes=(Step("move", "Move it into the leftmost one"),),
                        no=(Step("stay", "Leave it where it is"),),
                    ),
                ),
            ),
            SUM,
            end("answer", "Checksum"),
        )
    ),
    whole_files,
)


def sample(seed: int = 9, files: int = 60) -> str:
    """A disk map line: file sizes 1 to 9, gaps 0 to 9."""
    rng = random.Random(seed)
    digits = [str(rng.randint(1, 9)) + str(rng.randint(0, 9)) for _ in range(files)]
    return "".join(digits)[:-1] + "\n"


DAY = Day(9, "Disk Fragmenter", (PART1, PART2), sample)
