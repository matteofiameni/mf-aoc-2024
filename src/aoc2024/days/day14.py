"""Day 14: Restroom Redoubt. Robots wrap around; the picture comes when none overlap.

The floor is 101 tiles wide and 103 tall, as the puzzle states; the input does not repeat it.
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


# Fixed by the puzzle. Inferring them from where the robots start would fail on any input
# where no robot happens to start on the last column or row.
WIDTH, HEIGHT = 101, 103


def floor(source: Source, t: Tracer) -> tuple[list[Robot], int, int]:
    robots: list[Robot] = []
    for line in source.lines():
        x, y, vx, vy = source.ints(line.span)
        robots.append(Robot(x, y, vx.value, vy.value, line.span))
        t.at("read", line.span, robots=len(robots))
    return robots, WIDTH, HEIGHT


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


SIZE = Loop("lines", "For each line", (Step("read", "Read position and velocity"),))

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


def tree() -> list[tuple[int, int]]:
    """A fir tree in a frame: rows of 1, 3, 5... tiles, then a trunk."""
    left, top = 38, 40
    tiles = [(50 + dx, top + 2 + row) for row in range(10) for dx in range(-row, row + 1)]
    tiles += [(50 + dx, top + 12 + row) for row in range(3) for dx in (-1, 0, 1)]
    tiles += [(x, y) for x in range(left, left + 25) for y in (top, top + 16)]
    tiles += [(x, y) for x in (left, left + 24) for y in range(top + 1, top + 16)]
    return tiles


def sample(seed: int = 14, robots: int = 500) -> str:
    """Robots on the puzzle's floor that draw a framed fir tree at some second, and share a
    tile at every second before it.

    Robots are placed by choosing where they stand at that second and winding them back: the
    picture, plus scattered robots up to `robots`. A draw is kept only when every earlier
    second has a clash, so the picture is the first second the solver can stop at.
    """
    rng = random.Random(seed)
    target = tree()
    while True:
        when = rng.randint(150, 300)
        free = [(x, y) for x in range(WIDTH) for y in range(HEIGHT) if (x, y) not in set(target)]
        tiles = target + rng.sample(free, robots - len(target))
        rng.shuffle(tiles)
        placed: list[tuple[int, int, int, int]] = []
        for x, y in tiles:
            vx, vy = rng.randint(1 - WIDTH, WIDTH - 1), rng.randint(1 - HEIGHT, HEIGHT - 1)
            placed.append(((x - when * vx) % WIDTH, (y - when * vy) % HEIGHT, vx, vy))
        if all(
            len({((x + s * vx) % WIDTH, (y + s * vy) % HEIGHT) for x, y, vx, vy in placed})
            < len(placed)
            for s in range(1, when)
        ):
            return "".join(f"p={x},{y} v={vx},{vy}\n" for x, y, vx, vy in placed)


DAY = Day(14, "Restroom Redoubt", (PART1, PART2), sample)
