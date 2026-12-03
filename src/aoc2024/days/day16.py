"""Day 16: Reindeer Maze. Dijkstra over tile and facing, where every turn costs a thousand steps."""

import random
from heapq import heapify, heappop, heappush

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer

STEP, TURN = 1, 1000
FACING = "^>v<"
EAST = 1
UNSEEN = 1 << 62


def cell(at: int) -> Span:
    return Span(at, at + 1)


def find(source: Source, t: Tracer) -> tuple[int, int, tuple[int, ...]]:
    """Offsets of S and E, and how far each facing moves through the text.

    A state is `offset * 4 + facing`: the maze is walled all round, so stepping by the
    line stride never leaves the grid and the text itself is the map.
    """
    text = source.text
    start, goal = text.index("S"), text.index("E")
    stride = source.starts[1]
    srow, scol = source.where(start)
    erow, ecol = source.where(goal)
    t.at("find", cell(start), cell(goal), start=f"{srow},{scol}", end=f"{erow},{ecol}")
    return start, goal, (-stride, 1, stride, -1)


def lowest(source: Source, t: Tracer) -> int:
    text = source.text
    start, goal, moves = find(source, t)
    score = [UNSEEN] * (4 * len(text))
    queue = [(0, start * 4 + EAST)]
    settled = 0
    while queue:
        cost, state = heappop(queue)
        if score[state] != UNSEEN:
            continue
        score[state] = cost
        settled += 1
        at, facing = divmod(state, 4)
        t.at("settle", cell(at), score=cost, facing=FACING[facing], settled=settled)
        if at == goal:
            t.at("arrive", cell(at), score=cost)
            t.at("answer", score=cost)
            return cost
        ahead = at + moves[facing]
        if text[ahead] != "#" and score[ahead * 4 + facing] == UNSEEN:
            heappush(queue, (cost + STEP, ahead * 4 + facing))
        for turn in ((facing + 1) % 4, (facing + 3) % 4):
            if score[at * 4 + turn] == UNSEEN:
                heappush(queue, (cost + TURN, at * 4 + turn))
        t.at("push", *([cell(ahead)] if text[ahead] != "#" else []), queued=len(queue))
    raise ValueError("the end tile cannot be reached")


def explore(
    source: Source,
    t: Tracer,
    node: str,
    *,
    sources: list[int],
    moves: tuple[int, ...],
    goal: int,
    limit: int,
) -> tuple[list[int], int]:
    """Cheapest score of every state from `sources`, up to `limit`.

    When `limit` is unknown (UNSEEN) the first time `goal` settles sets it: nothing more
    expensive than the best score can lie on a best path, so the search stops there.
    """
    text = source.text
    score = [UNSEEN] * (4 * len(text))
    queue = [(0, state) for state in sources]
    heapify(queue)
    settled = 0
    while queue:
        cost, state = heappop(queue)
        if cost > limit:
            break
        if score[state] != UNSEEN:
            continue
        score[state] = cost
        settled += 1
        at, facing = divmod(state, 4)
        if at == goal and limit == UNSEEN:
            limit = cost
        t.at(node, cell(at), score=cost, facing=FACING[facing], settled=settled)
        ahead = at + moves[facing]
        if text[ahead] != "#" and score[ahead * 4 + facing] == UNSEEN:
            heappush(queue, (cost + STEP, ahead * 4 + facing))
        for turn in ((facing + 1) % 4, (facing + 3) % 4):
            if score[at * 4 + turn] == UNSEEN:
                heappush(queue, (cost + TURN, at * 4 + turn))
    return score, limit


def seats(source: Source, t: Tracer) -> int:
    text = source.text
    start, goal, moves = find(source, t)
    ahead, best = explore(
        source, t, "from", sources=[start * 4 + EAST], moves=moves, goal=goal, limit=UNSEEN
    )
    t.at("best", cell(goal), best=best)
    # Searching from the end with every facing reversed gives, for each state, the
    # cheapest way still to go: walking backwards is walking forwards facing the other way.
    back, _ = explore(
        source,
        t,
        "to",
        sources=[goal * 4 + k for k in range(4)],
        moves=moves,
        goal=start,
        limit=best,
    )
    count = 0
    for at, char in enumerate(text):
        if char not in ".SE":
            continue
        on_path = any(ahead[at * 4 + k] + back[at * 4 + (k + 2) % 4] == best for k in range(4))
        t.at("check", cell(at))
        if on_path:
            count += 1
            t.at("seat", cell(at), tiles=count)
        else:
            t.at("aside", cell(at), tiles=count)
    t.at("answer", tiles=count)
    return count


FIND = Step("find", "Find the start and the end tile")

PART1 = Part(
    "Find the cheapest way from start to end, paying 1 per step and 1000 per quarter turn.",
    Flow(
        (
            FIND,
            Loop(
                "queue",
                "Cheapest tile and facing first",
                (
                    Step("settle", "Settle its lowest score"),
                    Step("push", "Queue a step ahead and both turns"),
                ),
            ),
            Step("arrive", "First time on the end tile"),
            end("answer", "Lowest score"),
        )
    ),
    lowest,
)

PART2 = Part(
    "Count the tiles that lie on at least one of the cheapest paths.",
    Flow(
        (
            FIND,
            Loop(
                "forward",
                "Cheapest first, from the start",
                (Step("from", "Settle the score so far"),),
            ),
            Step("best", "Best score at the end tile"),
            Loop(
                "backward", "Cheapest first, from the end", (Step("to", "Settle the score to go"),)
            ),
            Loop(
                "tiles",
                "For each open tile",
                (
                    Branch(
                        "check",
                        "Some facing with so far + to go = best?",
                        yes=(Step("seat", "Count the tile"),),
                        no=(Step("aside", "Leave it out"),),
                    ),
                ),
            ),
            end("answer", "Tiles on a best path"),
        )
    ),
    seats,
)


def sample(seed: int = 16, width: int = 31, height: int = 21, shortcuts: int = 40) -> str:
    """A carved maze with extra openings, so that several paths tie for the best score."""
    rng = random.Random(seed)
    grid = [["#"] * width for _ in range(height)]
    # Depth-first carving on odd cells gives a perfect maze: one path between any two cells.
    stack = [(height - 2, 1)]
    grid[height - 2][1] = "."
    while stack:
        row, col = stack[-1]
        options = [
            (row + dr, col + dc)
            for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
            if 0 < row + dr < height - 1
            and 0 < col + dc < width - 1
            and grid[row + dr][col + dc] == "#"
        ]
        if not options:
            stack.pop()
            continue
        nrow, ncol = rng.choice(options)
        grid[(row + nrow) // 2][(col + ncol) // 2] = "."
        grid[nrow][ncol] = "."
        stack.append((nrow, ncol))
    # Knocking out walls between two corridors makes loops, hence ties.
    for _ in range(shortcuts):
        row, col = rng.randrange(1, height - 1), rng.randrange(1, width - 1)
        if (row + col) % 2 == 1:
            grid[row][col] = "."
    grid[height - 2][1] = "S"
    grid[1][width - 2] = "E"
    return "".join("".join(line) + "\n" for line in grid)


DAY = Day(16, "Reindeer Maze", (PART1, PART2), sample)
