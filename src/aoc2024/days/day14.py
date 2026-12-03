"""Day 14: Restroom Redoubt. Robots wrap around; the picture comes when none overlap.

The floor size is not written in the input. Robots start everywhere on the floor, so it is
taken from their extent: one column past the largest x, one row past the largest y. On the
real input that gives 101 by 103, and it lets the generated sample use a smaller floor.
"""

import random
from dataclasses import dataclass

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span, Token
from ..engine.trace import Tracer


@dataclass(frozen=True, slots=True)
class Robot:
    x: Token[int]
    y: Token[int]
    vx: int
    vy: int
    span: Span


def floor(source: Source, t: Tracer) -> tuple[list[Robot], int, int]:
    robots: list[Robot] = []
    for line in source.lines():
        x, y, vx, vy = source.ints(line.span)
        robots.append(Robot(x, y, vx.value, vy.value, line.span))
    widest = max(robots, key=lambda robot: robot.x.value)
    tallest = max(robots, key=lambda robot: robot.y.value)
    width, height = widest.x.value + 1, tallest.y.value + 1
    t.at("size", widest.x.span, tallest.y.span, width=width, height=height, robots=len(robots))
    return robots, width, height


def safety(source: Source, t: Tracer) -> int:
    robots, width, height = floor(source, t)
    mid_x, mid_y = width // 2, height // 2
    quadrants = [0, 0, 0, 0]
    for robot in robots:
        x = (robot.x.value + 100 * robot.vx) % width
        y = (robot.y.value + 100 * robot.vy) % height
        t.at("move", robot.span, x=x, y=y)
        t.at("middle", robot.span)
        if x == mid_x or y == mid_y:
            t.at("ignore", robot.span)
        else:
            quadrant = (x > mid_x) + 2 * (y > mid_y)
            quadrants[quadrant] += 1
            t.at("quadrant", robot.span, quadrant=quadrant + 1, count=quadrants[quadrant])
    product = quadrants[0] * quadrants[1] * quadrants[2] * quadrants[3]
    t.at("product", product=product)
    t.at("answer", safety=product)
    return product


def first_clash(robots: list[Robot], width: int, height: int, second: int) -> tuple[int, int]:
    """Indices of the first two robots found on the same tile, or (-1, -1)."""
    taken: dict[tuple[int, int], int] = {}
    for i, robot in enumerate(robots):
        tile = (
            (robot.x.value + second * robot.vx) % width,
            (robot.y.value + second * robot.vy) % height,
        )
        # Stopping at the first clash keeps the search fast: most seconds clash early.
        if tile in taken:
            return taken[tile], i
        taken[tile] = i
    return -1, -1


def picture(source: Source, t: Tracer) -> int:
    robots, width, height = floor(source, t)
    # Positions repeat after width * height seconds, so the search space is finite.
    for second in range(1, width * height + 1):
        a, b = first_clash(robots, width, height, second)
        t.at("overlap", second=second)
        if a >= 0:
            t.at("collide", robots[a].span, robots[b].span, second=second)
        else:
            t.at("picture", second=second)
            t.at("answer", second=second)
            return second
    raise ValueError("the robots never stand on separate tiles")


SIZE = Step("size", "Size the floor from the robots' extent")

PART1 = Part(
    "Move every robot for 100 seconds and multiply the robot counts of the four quadrants.",
    Flow(
        (
            SIZE,
            Loop(
                "robots",
                "For each robot",
                (
                    Step("move", "Jump 100 seconds ahead, wrapping"),
                    Branch(
                        "middle",
                        "On the middle row or column?",
                        yes=(Step("ignore", "Leave it out"),),
                        no=(Step("quadrant", "Count it in its quadrant"),),
                    ),
                ),
            ),
            Step("product", "Multiply the four counts"),
            end("answer", "Safety factor"),
        )
    ),
    safety,
)

PART2 = Part(
    "Find the first second at which every robot stands on a tile of its own.",
    Flow(
        (
            SIZE,
            Loop(
                "seconds",
                "For each second, from 1",
                (
                    Branch(
                        "overlap",
                        "Do two robots share a tile?",
                        yes=(Step("collide", "Not yet: try the next second"),),
                        no=(Step("picture", "Every robot alone: the picture"),),
                    ),
                ),
            ),
            end("answer", "Seconds until the picture"),
        )
    ),
    picture,
)


def tree(width: int) -> list[tuple[int, int]]:
    """A small fir tree: rows of 1, 3, 5... tiles, then a trunk, near the top left."""
    tiles = [(width // 2 + dx, 1 + row) for row in range(7) for dx in range(-row, row + 1)]
    tiles += [(width // 2 + dx, 8 + row) for row in range(2) for dx in (-1, 0, 1)]
    return tiles


def sample(seed: int = 14, width: int = 25, height: int = 19) -> str:
    """Robots that draw a fir tree at some second, and overlap at every second before it.

    Robots are placed by choosing where they stand at that second and winding them back.
    A draw is kept only when every earlier second has a clash and the start positions
    touch the last column and row, so that the solver infers the same floor size.
    """
    rng = random.Random(seed)
    target = tree(width)
    while True:
        when = rng.randint(30, 60)
        robots: list[tuple[int, int, int, int]] = []
        for x, y in target:
            vx, vy = rng.randint(1 - width, width - 1), rng.randint(1 - height, height - 1)
            robots.append(((x - when * vx) % width, (y - when * vy) % height, vx, vy))
        if max(r[0] for r in robots) != width - 1 or max(r[1] for r in robots) != height - 1:
            continue
        if all(
            len({((x + s * vx) % width, (y + s * vy) % height) for x, y, vx, vy in robots})
            < len(robots)
            for s in range(1, when)
        ):
            return "".join(f"p={x},{y} v={vx},{vy}\n" for x, y, vx, vy in robots)


DAY = Day(14, "Restroom Redoubt", (PART1, PART2), sample)
