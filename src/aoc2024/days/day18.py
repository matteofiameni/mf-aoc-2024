"""Day 18: RAM Run. Breadth-first search among fallen bytes, then a bisection for the cut."""

import random
from collections import deque

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span, Token
from ..engine.trace import NullTracer, Tracer

type Cell = tuple[int, int]

# Fixed by the puzzle, not by the input: coordinates run from 0 to 70, and part 1 looks at
# the grid once the first kilobyte has fallen. Deriving them from the bytes would depend on
# where the bytes happen to land.
SIZE = 70
FALLEN = 1024


def read(source: Source, t: Tracer) -> list[Token[Cell]]:
    """The bytes in falling order."""
    falling: list[Token[Cell]] = []
    for line in source.lines():
        x, y = source.ints(line.span)
        falling.append(Token((x.value, y.value), line.span))
        t.at("read", line.span, x=x.value, y=y.value, bytes=len(falling))
    return falling


def escape(falling: list[Token[Cell]], count: int, size: int, t: Tracer) -> int | None:
    """Fewest steps from the top-left to the bottom-right once `count` bytes have fallen."""
    blocked = {token.value: token.span for token in falling[:count]}
    steps = {(0, 0): 0}
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        distance = steps[x, y]
        walls: list[Span] = []
        for nx, ny in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
            if not (0 <= nx <= size and 0 <= ny <= size):
                continue
            if (nx, ny) in blocked:
                walls.append(blocked[nx, ny])
            elif (nx, ny) not in steps:
                steps[nx, ny] = distance + 1
                queue.append((nx, ny))
        # The spans are the bytes walling this cell in: they shape the way out.
        t.at("visit", *walls, x=x, y=y, steps=distance)
        if x == y == size:
            return distance
    return None


def shortest(source: Source, t: Tracer) -> int:
    falling = read(source, t)
    steps = escape(falling, FALLEN, SIZE, t)
    if steps is None:
        raise ValueError("the exit cannot be reached")
    t.at("answer", steps=steps)
    return steps


def cut(source: Source, t: Tracer) -> str:
    falling = read(source, t)
    # Reachability only gets worse as bytes fall, so the first blocking byte can be bisected:
    # `low` bytes leave the exit open, `high` bytes close it.
    low, high = 0, len(falling)
    if escape(falling, high, SIZE, NullTracer()) is not None:
        raise ValueError("the exit never gets cut off")
    while high - low > 1:
        middle = (low + high) // 2
        token = falling[middle - 1]
        t.at("drop", token.span, low=low, high=high, middle=middle)
        open_ = escape(falling, middle, SIZE, t) is not None
        t.at("open", token.span)
        if open_:
            low = middle
            t.at("later", token.span, low=low)
        else:
            high = middle
            t.at("earlier", token.span, high=high)
    blocker = falling[high - 1]
    answer = source.text[blocker.span.start : blocker.span.end]
    t.at("answer", blocker.span, byte=answer)
    return answer


READ = Loop("bytes", "For each falling byte", (Step("read", "Read its X,Y"),))
VISIT = Step("visit", "Visit the nearest unvisited cell")

PART1 = Part(
    "After the first kilobyte has fallen, count the fewest steps from corner to corner.",
    Flow(
        (
            READ,
            Loop("walk", "Breadth-first from the top-left", (VISIT,)),
            end("answer", "Steps to the exit"),
        )
    ),
    shortest,
)

PART2 = Part(
    "Find the first byte whose fall leaves no way from corner to corner.",
    Flow(
        (
            READ,
            Loop(
                "search",
                "Until one byte is left in the range",
                (
                    Step("drop", "Let the bytes up to the middle fall"),
                    Loop("walk", "Breadth-first from the top-left", (VISIT,)),
                    Branch(
                        "open",
                        "Is the exit still reachable?",
                        yes=(Step("later", "The cut comes after the middle"),),
                        no=(Step("earlier", "The cut is the middle or before"),),
                    ),
                ),
            ),
            end("answer", "Coordinates of the cutting byte"),
        )
    ),
    cut,
)


def sample(seed: int = 18, after: int = 150) -> str:
    """Bytes on the puzzle's 71 x 71 grid, in random order, up to a little after the cut."""
    rng = random.Random(seed)
    corners = {(0, 0), (SIZE, SIZE)}
    cells = [(x, y) for x in range(SIZE + 1) for y in range(SIZE + 1) if (x, y) not in corners]
    quiet = NullTracer()
    while True:
        rng.shuffle(cells)
        falling = [Token(cell, Span(0, 0)) for cell in cells]
        if escape(falling, FALLEN, SIZE, quiet) is None:
            continue
        # The first count of bytes that closes the exit, found the same way part 2 does.
        low, high = FALLEN, len(falling)
        while high - low > 1:
            middle = (low + high) // 2
            if escape(falling, middle, SIZE, quiet) is None:
                high = middle
            else:
                low = middle
        return "".join(f"{x},{y}\n" for x, y in cells[: high + after])


DAY = Day(18, "RAM Run", (PART1, PART2), sample)
