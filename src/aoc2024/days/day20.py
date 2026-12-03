"""Day 20: Race Condition. Number the single track, then count shortcuts within a radius."""

import random
from collections import deque
from collections.abc import Callable
from operator import sub

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import NullTracer, Tracer

LEAST = 100
WALL = -(1 << 40)


def cell(at: int) -> Span:
    return Span(at, at + 1)


def track(source: Source, t: Tracer) -> list[int]:
    """Offsets of the track cells in race order: index i is reached at picosecond i."""
    text = source.text
    start, goal = text.index("S"), text.index("E")
    srow, scol = source.where(start)
    erow, ecol = source.where(goal)
    t.at("find", cell(start), cell(goal), start=f"{srow},{scol}", end=f"{erow},{ecol}")
    stride = source.starts[1]
    order = [start]
    seen = {start}
    queue = deque([start])
    while queue:
        at = queue.popleft()
        t.at("number", cell(at), time=len(order) - len(queue) - 1)
        for step in (-stride, 1, stride, -1):
            near = at + step
            if text[near] != "#" and near not in seen:
                seen.add(near)
                order.append(near)
                queue.append(near)
    return order


def cheats(source: Source, t: Tracer, radius: int, least: int = LEAST) -> int:
    order = track(source, t)
    stride = source.starts[1]
    width = stride - 1
    # Time of every cell on a grid padded by `radius` on each side, walls far below zero, so
    # that the diamond around any track cell can be sliced without bounds checks.
    padded = width + 2 * radius
    rows = len(source.starts) - (1 if source.text.endswith("\n") else 0)
    time = [WALL] * ((rows + 2 * radius) * padded)

    def flat(at: int) -> int:
        row, col = divmod(at, stride)
        return (row + radius) * padded + col + radius

    for i, at in enumerate(order):
        time[flat(at)] = i
    # A cheat from p to q within the diamond saves time[q] - time[p] - |dr| - |dc|. Row by
    # row, |dc| is a fixed pattern, so each row is one slice compared in C, not cell by cell.
    shape: list[tuple[int, int, list[int]]] = []
    for dr in range(-radius, radius + 1):
        reach = radius - abs(dr)
        shape.append((dr * padded - reach, abs(dr), [abs(dc) for dc in range(-reach, reach + 1)]))
    total = 0
    for i, at in enumerate(order):
        p = flat(at)
        found = 0
        for left, rise, cost in shape:
            need: Callable[[int], bool] = (i + least + rise).__le__
            found += sum(map(need, map(sub, time[p + left : p + left + len(cost)], cost)))
        t.at("pays", cell(at), time=i)
        if found:
            total += found
            t.at("add", cell(at), cheats=found, total=total)
        else:
            t.at("none", cell(at), total=total)
    t.at("answer", total=total)
    return total


def short(source: Source, t: Tracer) -> int:
    return cheats(source, t, 2)


def long(source: Source, t: Tracer) -> int:
    return cheats(source, t, 20)


def flow(radius: int) -> Flow:
    return Flow(
        (
            Step("find", "Find the start and the end"),
            Loop(
                "walk",
                "Along the track from the start",
                (Step("number", "Number the cell by its time"),),
            ),
            Loop(
                "cells",
                "For each track cell",
                (
                    Branch(
                        "pays",
                        f"Any landing within {radius} saving ≥ {LEAST}?",
                        yes=(Step("add", "Add those cheats"),),
                        no=(Step("none", "No cheat from here pays off"),),
                    ),
                ),
            ),
            end("answer", "Cheats saving enough"),
        )
    )


PART1 = Part(
    "Count the shortcuts of up to 2 moves through walls that save at least 100 picoseconds.",
    flow(2),
    short,
)

PART2 = Part(
    "Same count when a shortcut may last up to 20 moves.",
    flow(20),
    long,
)


def sample(seed: int = 20, width: int = 39, height: int = 29) -> str:
    """One long winding track with no branches, like the real one, on a small grid.

    A carved maze holds a single path between any two cells; keeping only the path from
    the start to the cell farthest from it gives a track whose neighbouring corridors are
    often far apart in time, so some cheats save 100 picoseconds and others save little.
    """
    rng = random.Random(seed)
    while True:
        start: tuple[int, int] = (height - 2, 1)
        parent: dict[tuple[int, int], tuple[int, int]] = {start: start}
        depth: dict[tuple[int, int], int] = {start: 0}
        stack: list[tuple[int, int]] = [start]
        while stack:
            row, col = stack[-1]
            options = [
                (row + dr, col + dc)
                for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
                if 0 < row + dr < height - 1
                and 0 < col + dc < width - 1
                and (row + dr, col + dc) not in parent
            ]
            if not options:
                stack.pop()
                continue
            nxt = rng.choice(options)
            parent[nxt] = (row, col)
            depth[nxt] = depth[row, col] + 1
            stack.append(nxt)
        grid = [["#"] * width for _ in range(height)]
        here = max(depth, key=lambda node: depth[node])
        grid[here[0]][here[1]] = "E"
        while here != start:
            back = parent[here]
            grid[(here[0] + back[0]) // 2][(here[1] + back[1]) // 2] = "."
            grid[back[0]][back[1]] = "."
            here = back
        grid[start[0]][start[1]] = "S"
        text = "".join("".join(line) + "\n" for line in grid)
        if short(Source(text), NullTracer()):
            return text


DAY = Day(20, "Race Condition", (PART1, PART2), sample)
