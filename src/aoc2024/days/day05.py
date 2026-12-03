"""Day 5: Print Queue. Page ordering rules checked, and enforced, on each update."""

import random

from ..engine.day import Day, Part
from ..engine.flow import Branch, Flow, Loop, Step, end
from ..engine.source import Source, Token
from ..engine.trace import Tracer

type Rules = set[tuple[int, int]]


def read(source: Source, t: Tracer) -> tuple[Rules, list[list[Token[int]]]]:
    """The rules as (earlier, later) pairs, and the updates as lists of pages."""
    rules: Rules = set()
    updates: list[list[Token[int]]] = []
    for line in source.lines():
        if "|" in line.value:
            earlier, later = source.ints(line.span)
            rules.add((earlier.value, later.value))
            t.at("rule", line.span, earlier=earlier.value, later=later.value, rules=len(rules))
        elif line.value:
            updates.append(source.ints(line.span))
    return rules, updates


def first_fault(pages: list[Token[int]], rules: Rules) -> tuple[int, int] | None:
    """The first page with a later page that must precede it, as two indexes."""
    for i, page in enumerate(pages):
        for j in range(i + 1, len(pages)):
            if (pages[j].value, page.value) in rules:
                return i, j
    return None


def ordered(source: Source, t: Tracer) -> int:
    rules, updates = read(source, t)
    total = 0
    for pages in updates:
        ok = True
        for i, page in enumerate(pages):
            later = [q for q in pages[i + 1 :] if (q.value, page.value) in rules]
            t.at("page", page.span, page=page.value, total=total)
            if later:
                t.at("broken", page.span, later[0].span, must_follow=later[0].value)
                ok = False
                break
            t.at("next", page.span)
        if ok:
            middle = pages[len(pages) // 2]
            total += middle.value
            t.at("middle", middle.span, middle=middle.value, total=total)
    t.at("answer", total=total)
    return total


def reordered(source: Source, t: Tracer) -> int:
    rules, updates = read(source, t)
    total = 0
    for pages in updates:
        fault = first_fault(pages, rules)
        whole = (pages[0].span, pages[-1].span)
        t.at("ordered", *whole, pages=len(pages), total=total)
        if fault is None:
            t.at("skip", *whole)
            continue
        # The rules cover every pair inside an update, so a page's place is simply how
        # many of the other pages must come before it.
        place: dict[int, Token[int]] = {}
        for page in pages:
            before = sum((q.value, page.value) in rules for q in pages)
            place[before] = page
            t.at("rank", page.span, page=page.value, place=before)
        middle = place[len(pages) // 2]
        total += middle.value
        t.at("middle", middle.span, middle=middle.value, total=total)
    t.at("answer", total=total)
    return total


RULES = Loop("rules", "For each ordering rule", (Step("rule", "Remember X before Y"),))

PART1 = Part(
    "Add up the middle pages of the updates that already respect every rule.",
    Flow(
        (
            RULES,
            Loop(
                "updates",
                "For each update",
                (
                    Loop(
                        "pages",
                        "For each page, left to right",
                        (
                            Branch(
                                "page",
                                "Must a later page come before it?",
                                yes=(Step("broken", "Out of order: drop the update"),),
                                no=(Step("next", "Go on to the next page"),),
                            ),
                        ),
                    ),
                    Step("middle", "In order: add its middle page"),
                ),
            ),
            end("answer", "Sum of middle pages"),
        )
    ),
    ordered,
)

PART2 = Part(
    "Put the badly ordered updates in order, and add up their new middle pages.",
    Flow(
        (
            RULES,
            Loop(
                "updates",
                "For each update",
                (
                    Branch(
                        "ordered",
                        "Already in order?",
                        yes=(Step("skip", "Leave it out"),),
                        no=(
                            Loop(
                                "pages",
                                "For each page",
                                (Step("rank", "Count the pages it must follow"),),
                            ),
                            Step("middle", "Add the page ranked in the middle"),
                        ),
                    ),
                ),
            ),
            end("answer", "Sum of fixed middle pages"),
        )
    ),
    reordered,
)


def sample(seed: int = 5, pages: int = 10, updates: int = 12) -> str:
    """Rules that order every pair of a few pages, then updates, some shuffled."""
    rng = random.Random(seed)
    order = rng.sample(range(10, 100), pages)
    # Like the real input, every pair of pages has its rule, so ranking pages works.
    rules = [f"{a}|{b}" for i, a in enumerate(order) for b in order[i + 1 :]]
    rng.shuffle(rules)
    lines: list[str] = []
    for _ in range(updates):
        picked = sorted(rng.sample(range(pages), rng.choice((3, 5, 7))))
        update = [order[i] for i in picked]
        if rng.random() < 0.5:
            rng.shuffle(update)
        lines.append(",".join(map(str, update)))
    return "\n".join(rules) + "\n\n" + "\n".join(lines) + "\n"


DAY = Day(5, "Print Queue", (PART1, PART2), sample)
