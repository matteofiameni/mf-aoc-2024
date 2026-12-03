import pytest

from aoc2024.days import DAYS
from aoc2024.engine.day import Day, record, solve
from aoc2024.engine.flow import Loop, walk

CASES = {
    1: ("4   4\n2   4\n9   1\n", (6, 8)),
    2: ("1 2 4 7\n7 6 4 1\n1 5 6\n3 2 4 5\n5 5 5\n", (2, 4)),
    3: ("xmul(2,3)%mul(4*mul(11,10)don't()_mul(5,5)do()mul(1,1)mul(1000,2)\n", (142, 117)),
}


@pytest.mark.parametrize("number", sorted(CASES))
def test_answers_on_own_data(number: int) -> None:
    text, expected = CASES[number]
    assert tuple(solve(part, text).answer for part in DAYS[number].parts) == expected


@pytest.mark.parametrize("day", DAYS.values(), ids=lambda day: f"day{day.number:02d}")
def test_sample_reaches_every_node_and_records_like_it_solves(day: Day) -> None:
    text = day.sample()
    for part in day.parts:
        answer, recorder = record(part, text)
        assert answer == solve(part, text).answer
        # Loops report nothing themselves; every other node must run on the sample.
        silent = {
            node.id
            for node, _ in walk(part.flow.body)
            if not isinstance(node, Loop) and recorder.hits[part.flow.index[node.id]] == 0
        }
        assert not silent, f"never reached on the sample: {silent}"
        for event in recorder.events:
            for span in event.spans:
                assert 0 <= span.start <= span.end <= len(text)


def test_registry_is_ordered_and_complete() -> None:
    assert list(DAYS) == sorted(DAYS)
    assert all(len(day.parts) in (1, 2) for day in DAYS.values())
