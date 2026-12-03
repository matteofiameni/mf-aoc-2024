"""Day 6: Guard Gallivant. A guard who turns right at walls, and the walls that trap her."""

import random
from bisect import bisect_left
from dataclasses import dataclass

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import NullTracer, Tracer

# Up, right, down, left: turning right is the next index.
MOVES = ((-1, 0), (0, 1), (1, 0), (0, -1))
ARROWS = "↑→↓←"
GUARD, WALL = "^", "#"

type State = tuple[int, int, int]


@dataclass(frozen=True, slots=True)
class Lab:
    rows: list[str]
    height: int
    width: int
    start: tuple[int, int]
    # Wall positions by row and by column, sorted, to find the next wall with a bisect.
    in_row: list[list[int]]
    in_col: list[list[int]]


def read(source: Source) -> Lab:
    rows = [line.value for line in source.lines()]
    height, width = len(rows), len(rows[0])
    in_row: list[list[int]] = [[] for _ in range(height)]
    in_col: list[list[int]] = [[] for _ in range(width)]
    start = (0, 0)
    for r, line in enumerate(rows):
        for c, char in enumerate(line):
            if char == WALL:
                in_row[r].append(c)
                in_col[c].append(r)
            elif char == GUARD:
                start = (r, c)
    return Lab(rows, height, width, start, in_row, in_col)


def cell(source: Source, r: int, c: int) -> Span:
    offset = source.starts[r] + c
    return Span(offset, offset + 1)


def blocked(lab: Lab, r: int, c: int, extra: tuple[int, int] | None) -> bool:
    return lab.rows[r][c] == WALL or (r, c) == extra


def route(source: Source, lab: Lab, t: Tracer, node: str) -> list[tuple[int, int, State]]:
    """Walks the guard out of the map, cell by cell.

    Returns every cell in the order she first enters it, with her state just before.
    """
    r, c = lab.start
    d = 0
    firsts: list[tuple[int, int, State]] = [(r, c, (r, c, d))]
    seen = {(r, c)}
    while True:
        nr, nc = r + MOVES[d][0], c + MOVES[d][1]
        if not (0 <= nr < lab.height and 0 <= nc < lab.width):
            return firsts
        t.at(node, cell(source, nr, nc), heading=ARROWS[d])
        if blocked(lab, nr, nc, None):
            d = (d + 1) % 4
            t.at("turn", cell(source, r, c), heading=ARROWS[d])
            continue
        if (nr, nc) not in seen:
            seen.add((nr, nc))
            firsts.append((nr, nc, (r, c, d)))
        r, c = nr, nc
        t.at("move", cell(source, r, c), visited=len(seen))


def patrol(source: Source, t: Tracer) -> int:
    lab = read(source)
    t.at("start", cell(source, *lab.start), heading=ARROWS[0])
    visited = len(route(source, lab, t, "ahead"))
    t.at("answer", visited=visited)
    return visited


def next_wall(lab: Lab, state: State, extra: tuple[int, int]) -> int | None:
    """Row or column of the first wall ahead, the extra one included, or None if none."""
    r, c, d = state
    er, ec = extra
    if d in (0, 2):
        walls, here, line, extra_at = lab.in_col[c], r, ec == c, er
    else:
        walls, here, line, extra_at = lab.in_row[r], c, er == r, ec
    i = bisect_left(walls, here)
    if d in (0, 3):
        best = walls[i - 1] if i > 0 else None
        if line and extra_at < here and (best is None or extra_at > best):
            best = extra_at
    else:
        best = walls[i] if i < len(walls) else None
        if line and extra_at > here and (best is None or extra_at < best):
            best = extra_at
    return best


def trapped(source: Source, lab: Lab, t: Tracer, state: State, extra: tuple[int, int]) -> bool:
    """Whether the guard, from `state`, ends up walking in circles.

    She slides from wall to wall; a loop shows up as a turn taken twice.
    """
    turns: set[State] = set()
    r, c, d = state
    while True:
        wall = next_wall(lab, (r, c, d), extra)
        if wall is None:
            return False
        # Stop just before the wall, then turn right.
        if d in (0, 2):
            r = wall - MOVES[d][0]
        else:
            c = wall - MOVES[d][1]
        d = (d + 1) % 4
        t.at("jump", cell(source, r, c), heading=ARROWS[d], turns=len(turns))
        if (r, c, d) in turns:
            return True
        turns.add((r, c, d))


def obstruct(source: Source, t: Tracer) -> int:
    lab = read(source)
    t.at("start", cell(source, *lab.start), heading=ARROWS[0])
    firsts = route(source, lab, t, "ahead")
    loops = 0
    # Only a cell on her route can change her walk; she meets it first right after the
    # recorded state, so the walk can resume from there instead of from the start.
    for r, c, before in firsts[1:]:
        spot = cell(source, r, c)
        t.at("place", spot, row=r, col=c)
        caught = trapped(source, lab, t, before, (r, c))
        t.at("repeat", spot)
        if caught:
            loops += 1
            t.at("count", spot, loops=loops)
        else:
            t.at("escape", spot, loops=loops)
    t.at("answer", loops=loops)
    return loops


WALK = (
    Step("start", "Find the guard, facing up"),
    Loop(
        "walk",
        "Until she steps off the map",
        (
            Branch(
                "ahead",
                "Is the cell ahead a wall?",
                yes=(Step("turn", "Turn right"),),
                no=(Step("move", "Step forward, mark the cell"),),
            ),
        ),
    ),
)

PART1 = Part(
    "Follow the guard until she leaves the map and count the cells she stands on.",
    Flow((*WALK, end("answer", "Distinct cells visited"))),
    patrol,
)

PART2 = Part(
    "Count the single extra walls, placed on her route, that keep her walking in circles.",
    Flow(
        (
            *WALK,
            Loop(
                "spots",
                "For each new cell on her route",
                (
                    Step("place", "Put a wall there"),
                    Loop(
                        "jumps",
                        "Until she leaves or repeats",
                        (Step("jump", "Slide to the next wall and turn"),),
                    ),
                    Branch(
                        "repeat",
                        "Did she repeat a turn?",
                        yes=(Step("count", "Count the trap"),),
                        no=(Step("escape", "She got out: no trap"),),
                    ),
                ),
            ),
            end("answer", "Walls that trap her"),
        )
    ),
    obstruct,
)


def sample(seed: int = 6, rows: int = 24, cols: int = 36) -> str:
    """A lab floor with scattered walls and the guard near the middle, facing up.

    Floors are drawn until one gives a long walk with a few possible traps.
    """
    rng = random.Random(seed)
    while True:
        grid = [[WALL if rng.random() < 0.07 else "." for _ in range(cols)] for _ in range(rows)]
        grid[rows // 2][cols // 2] = GUARD
        text = "".join("".join(row) + "\n" for row in grid)
        source = Source(text)
        lab = read(source)
        # The real guard always gets out; a drawn floor that traps her is drawn again.
        if trapped(source, lab, NullTracer(), (*lab.start, 0), (-1, -1)):
            continue
        if len(route(source, lab, NullTracer(), "ahead")) > 60 and (
            obstruct(source, NullTracer()) >= 3
        ):
            return text


DAY = Day(6, "Guard Gallivant", (PART1, PART2), sample)
