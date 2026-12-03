"""Day 18: RAM Run. Breadth-first search among fallen bytes, then a bisection for the cut."""

import random
from collections import deque

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span, Token
from ..engine.trace import NullTracer, Tracer

type Cell = tuple[int, int]

# The puzzle drops 1024 bytes on a 71 x 71 grid. Smaller grids get the same share of their
# cells, which is exactly 1024 on the real one.
PUZZLE_FALLEN, PUZZLE_CELLS = 1024, 71 * 71


def read(source: Source, t: Tracer) -> tuple[list[Token[Cell]], int, int]:
    """The bytes in falling order, the largest coordinate and how many fall before part 1."""
    falling: list[Token[Cell]] = []
    for line in source.lines():
        x, y = source.ints(line.span)
        falling.append(Token((x.value, y.value), line.span))
        t.at("read", line.span, x=x.value, y=y.value, bytes=len(falling))
    # The exit is the bottom-right corner, and some byte always lands on the last row or column.
    size = max(max(token.value) for token in falling)
    fallen = PUZZLE_FALLEN * (size + 1) ** 2 // PUZZLE_CELLS
    t.at("size", size=size + 1, fallen=fallen)
    return falling, size, fallen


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
    falling, size, fallen = read(source, t)
    steps = escape(falling, fallen, size, t)
    if steps is None:
        raise ValueError("the exit cannot be reached")
    t.at("answer", steps=steps)
    return steps


def cut(source: Source, t: Tracer) -> str:
    falling, size, _ = read(source, t)
    # Reachability only gets worse as bytes fall, so the first blocking byte can be bisected:
    # `low` bytes leave the exit open, `high` bytes close it.
    low, high = 0, len(falling)
    if escape(falling, high, size, NullTracer()) is not None:
        raise ValueError("the exit never gets cut off")
    while high - low > 1:
        middle = (low + high) // 2
        token = falling[middle - 1]
        t.at("drop", token.span, low=low, high=high, middle=middle)
        open_ = escape(falling, middle, size, t) is not None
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
SIZE = Step("size", "Size the grid by the largest coordinate")
VISIT = Step("visit", "Visit the nearest unvisited cell")

PART1 = Part(
    "After the first kilobyte has fallen, count the fewest steps from corner to corner.",
    Flow(
        (
            READ,
            SIZE,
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
            SIZE,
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


def sample(seed: int = 18, size: int = 9, count: int = 60) -> str:
    """Bytes falling on a small grid until, well before the end of the list, the exit is cut off."""
    rng = random.Random(seed)
    corners = {(0, 0), (size, size)}
    cells = [(x, y) for x in range(size + 1) for y in range(size + 1) if (x, y) not in corners]
    while True:
        rng.shuffle(cells)
        text = "".join(f"{x},{y}\n" for x, y in cells[:count])
        falling, top, fallen = read(Source(text), NullTracer())
        quiet = NullTracer()
        if (
            top == size
            and escape(falling, fallen, size, quiet) is not None
            and escape(falling, count * 2 // 3, size, quiet) is None
        ):
            return text


DAY = Day(18, "RAM Run", (PART1, PART2), sample)
