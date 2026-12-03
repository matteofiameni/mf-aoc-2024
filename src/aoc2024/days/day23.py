"""Day 23: LAN Party. Triangles around the t computers; Bron-Kerbosch finds the largest clique."""

import random
from dataclasses import dataclass, field

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Span
from ..engine.trace import Tracer


@dataclass(slots=True)
class Network:
    links: dict[str, set[str]] = field(default_factory=dict[str, set[str]])
    lines: dict[tuple[str, str], Span] = field(default_factory=dict[tuple[str, str], Span])
    """The input line of each link, both ways round."""
    names: dict[str, Span] = field(default_factory=dict[str, Span])
    """Where each computer is first named."""

    def line(self, a: str, b: str) -> Span:
        return self.lines[a, b]


def read(source: Source, t: Tracer) -> Network:
    net = Network()
    for line in source.lines():
        if not line.value:
            continue
        a, b = line.value.split("-")
        start = line.span.start
        net.names.setdefault(a, Span(start, start + len(a)))
        net.names.setdefault(b, Span(line.span.end - len(b), line.span.end))
        net.links.setdefault(a, set()).add(b)
        net.links.setdefault(b, set()).add(a)
        net.lines[a, b] = net.lines[b, a] = line.span
        t.at("link", line.span, a=a, b=b, computers=len(net.links))
    return net


def triangles(source: Source, t: Tracer) -> int:
    net = read(source, t)
    count = 0
    for a in sorted(name for name in net.links if name.startswith("t")):
        neighbours = sorted(net.links[a])
        for i, b in enumerate(neighbours):
            for c in neighbours[i + 1 :]:
                linked = c in net.links[b]
                t.at("linked", net.line(a, b), net.line(a, c), trio=f"{a},{b},{c}")
                if not linked:
                    t.at("open", net.line(a, b), net.line(a, c), triangles=count)
                    continue
                # Count a triangle from its smallest t computer only, so it is counted once.
                earlier = any(n.startswith("t") and n < a for n in (b, c))
                sides = (net.line(a, b), net.line(a, c), net.line(b, c))
                t.at("first", *sides, trio=f"{a},{b},{c}")
                if earlier:
                    t.at("again", *sides, triangles=count)
                else:
                    count += 1
                    t.at("count", *sides, triangles=count)
    t.at("answer", triangles=count)
    return count


def largest(source: Source, t: Tracer) -> str:
    net = read(source, t)
    links = net.links
    best: list[str] = []

    def search(clique: list[str], candidates: set[str], excluded: set[str]) -> None:
        nonlocal best
        spans = [net.names[name] for name in clique]
        fits = len(clique) + len(candidates) > len(best)
        t.at("bound", *spans, clique=len(clique), candidates=len(candidates), best=len(best))
        if not fits:
            # Even taking every candidate would not beat the best clique so far.
            t.at("prune", *spans, best=len(best))
            return
        t.at("done", *spans, candidates=len(candidates))
        if not candidates:
            # The bound passed, so this clique is larger than the best one.
            best = sorted(clique)
            t.at("best", *spans, best=len(best), names=",".join(best))
            return
        # Any maximal clique holds the pivot or one of its non-neighbours, so trying only
        # those still covers every clique while skipping most of the branches.
        pivot = max(candidates | excluded, key=lambda v: len(links[v] & candidates))
        t.at("pivot", net.names[pivot], pivot=pivot, skipped=len(links[pivot] & candidates))
        for v in sorted(candidates - links[pivot]):
            t.at("try", net.names[v], *spans, add=v, clique=len(clique) + 1)
            search([*clique, v], candidates & links[v], excluded & links[v])
            candidates = candidates - {v}
            excluded = excluded | {v}

    search([], set(links), set())
    answer = ",".join(best)
    t.at("answer", *(net.names[name] for name in best), size=len(best), password=answer)
    return answer


READ = Loop("lines", "For each link", (Step("link", "Note it on both computers"),))

PART1 = Part(
    "Count the groups of three linked computers where at least one name starts with t.",
    Flow(
        (
            READ,
            Loop(
                "ts",
                "For each computer starting with t",
                (
                    Loop(
                        "pairs",
                        "For each pair of its neighbours",
                        (
                            Branch(
                                "linked",
                                "Are the two linked as well?",
                                yes=(
                                    Branch(
                                        "first",
                                        "Is this its first t computer?",
                                        yes=(Step("count", "Count the triangle"),),
                                        no=(Step("again", "Already counted: skip"),),
                                    ),
                                ),
                                no=(Step("open", "No triangle"),),
                            ),
                        ),
                    ),
                ),
            ),
            end("answer", "Triangles with a t computer"),
        )
    ),
    triangles,
)

PART2 = Part(
    "Find the largest group of computers all linked to each other, names in order.",
    Flow(
        (
            READ,
            Loop(
                "search",
                "For each call of the search",
                (
                    Branch(
                        "bound",
                        "Can it still beat the best clique?",
                        yes=(
                            Branch(
                                "done",
                                "No candidate left to add?",
                                yes=(Step("best", "Keep it as the best clique"),),
                                no=(
                                    Step("pivot", "Pivot on the best-linked computer"),
                                    Loop(
                                        "tries",
                                        "For each candidate off the pivot",
                                        (Step("try", "Add it, search, then exclude it"),),
                                    ),
                                ),
                            ),
                        ),
                        no=(Step("prune", "Prune this branch"),),
                    ),
                ),
            ),
            end("answer", "Names of the largest clique"),
        )
    ),
    largest,
)


def sample(seed: int = 23, computers: int = 24, links: int = 56) -> str:
    """A sparse network with a planted clique of six, and a few t computers."""
    rng = random.Random(seed)
    letters = "abcdefghijklmnopqrsuvwxyz"
    names: list[str] = []
    while len(names) < computers:
        # About one name in five starts with t, as in a busy network of t computers.
        first = "t" if len(names) % 5 == 0 else rng.choice(letters)
        name = first + rng.choice(letters)
        if name not in names:
            names.append(name)
    edges: set[tuple[str, str]] = set()
    clique = rng.sample(names, 6)
    for i, a in enumerate(clique):
        for b in clique[i + 1 :]:
            edges.add((a, b))
    # Two t computers in one triangle, so that a triangle is met twice.
    ts = [name for name in names if name.startswith("t")]
    other = next(name for name in names if not name.startswith("t"))
    edges |= {(ts[0], ts[1]), (ts[0], other), (ts[1], other)}
    while len(edges) < links:
        a, b = rng.sample(names, 2)
        if (b, a) not in edges:
            edges.add((a, b))
    shuffled = sorted(edges)
    rng.shuffle(shuffled)
    return "".join(f"{a}-{b}\n" for a, b in shuffled)


DAY = Day(23, "LAN Party", (PART1, PART2), sample)
