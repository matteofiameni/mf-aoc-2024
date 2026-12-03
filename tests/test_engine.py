from aoc2024.engine.flow import Branch, Flow, Loop, Step, end
from aoc2024.engine.source import Source, Span
from aoc2024.engine.trace import Recorder, Timeline


def test_ints_point_at_their_text() -> None:
    source = Source("ab 12\n-7 x 300\n")
    line = list(source.lines())[1]
    tokens = source.ints(line.span)
    assert [t.value for t in tokens] == [-7, 300]
    assert [source.text[t.span.start : t.span.end] for t in tokens] == ["-7", "300"]


def test_lines_and_where() -> None:
    source = Source("ab\ncd\n")
    assert [line.value for line in source.lines()] == ["ab", "cd"]
    assert source.where(4) == (1, 1)


FLOW = Flow(
    (
        Loop("loop", "Each", (Step("a", "A"), Branch("b", "B?", yes=(Step("c", "C"),)))),
        end("z", "Z"),
    )
)


def recorded(limit: int = 100) -> Recorder:
    recorder = Recorder(FLOW, limit)
    recorder.at("a", Span(0, 2))
    recorder.at("b", Span(1, 3))
    recorder.at("c")
    recorder.at("a", Span(4, 5))
    recorder.at("z")
    return recorder


def test_timeline_counts_and_hits() -> None:
    timeline = Timeline(recorded(), 6)
    a = FLOW.index["a"]
    assert timeline.count(a, 0) == 0
    assert timeline.count(a, 1) == 1
    assert timeline.count(a, 5) == 2
    assert timeline.next_hit({a}, 1) == 4
    assert timeline.previous_hit({a}, 4) == 1
    assert timeline.next_hit({a}, 4) is None
    # Characters 0-1 first seen at event 0, 2 at event 1, 4 at event 3, 3 and 5 never.
    assert list(timeline.first) == [0, 0, 1, 5, 3, 5]


def test_cut_trace_keeps_exact_counts() -> None:
    recorder = recorded(limit=2)
    assert len(recorder.events) == 2
    assert recorder.truncated
    assert recorder.hits[FLOW.index["a"]] == 2
    assert recorder.total == 5


def test_duplicate_ids_are_refused() -> None:
    try:
        Flow((Step("a", "A"), Step("a", "B")))
    except ValueError:
        return
    raise AssertionError("duplicate ids accepted")
