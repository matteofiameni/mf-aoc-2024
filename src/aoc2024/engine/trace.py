"""What a solver reports while it runs, and the two ways to listen to it."""

from array import array
from bisect import bisect_right
from dataclasses import dataclass
from typing import Protocol

from .flow import Flow
from .source import Span

type Value = int | str


class Tracer(Protocol):
    def at(self, node: str, *spans: Span, **watch: Value) -> None:
        """The solver is executing `node`, looking at `spans` of the input.

        `watch` names the values worth showing at this point, like a debugger's watch list.
        """
        ...


class NullTracer:
    """Discards everything: the command line solves at full speed."""

    __slots__ = ()

    def at(self, node: str, *spans: Span, **watch: Value) -> None:
        pass


@dataclass(frozen=True, slots=True)
class Event:
    node: int
    spans: tuple[Span, ...]
    watch: dict[str, Value]


class Recorder:
    """Keeps the events of a run, up to a limit, and counts every node to the end.

    Past the limit the run goes on: the answer and the node counts stay exact, only the
    replay stops at the last kept event.
    """

    def __init__(self, flow: Flow, limit: int = 400_000) -> None:
        self.flow = flow
        self.limit = limit
        self.events: list[Event] = []
        self.hits = [0] * len(flow.ids)
        self.total = 0

    def at(self, node: str, *spans: Span, **watch: Value) -> None:
        index = self.flow.index[node]
        self.hits[index] += 1
        self.total += 1
        if len(self.events) < self.limit:
            self.events.append(Event(index, spans, watch))

    @property
    def truncated(self) -> bool:
        return self.total > len(self.events)


class Timeline:
    """Indexes a recorded run so that any cursor position answers in O(log n)."""

    def __init__(self, recorder: Recorder, size: int) -> None:
        self.events = recorder.events
        self.total = recorder.total
        self.hits = recorder.hits
        # positions[n] lists, in order, the events that ran node n.
        self.positions = [array("i") for _ in recorder.flow.ids]
        for i, event in enumerate(self.events):
            self.positions[event.node].append(i)
        # first[c] is the first event that looked at character c; untouched ones stay at n.
        n = len(self.events)
        self.first = array("i", [n]) * size
        for i, event in enumerate(self.events):
            for span in event.spans:
                for offset in range(span.start, min(span.end, size)):
                    self.first[offset] = min(self.first[offset], i)

    def __len__(self) -> int:
        return len(self.events)

    def count(self, node: int, cursor: int) -> int:
        """Times `node` ran in the first `cursor` events."""
        return bisect_right(self.positions[node], cursor - 1)

    def next_hit(self, nodes: set[int], cursor: int) -> int | None:
        """Cursor just after the next event of any of `nodes`, after the current one."""
        best: int | None = None
        for node in nodes:
            hits = self.positions[node]
            at = bisect_right(hits, cursor - 1)
            if at < len(hits) and (best is None or hits[at] < best):
                best = hits[at]
        return None if best is None else best + 1

    def previous_hit(self, nodes: set[int], cursor: int) -> int | None:
        """Cursor just after the latest event of any of `nodes` before the current one."""
        best: int | None = None
        for node in nodes:
            hits = self.positions[node]
            at = bisect_right(hits, cursor - 2) - 1
            if at >= 0 and (best is None or hits[at] > best):
                best = hits[at]
        return None if best is None else best + 1

    def watch(self, cursor: int, reach: int = 20_000) -> dict[str, Value]:
        """The latest value of every watched name up to the cursor, looking back `reach` events."""
        seen: dict[str, Value] = {}
        for i in range(cursor - 1, max(-1, cursor - 1 - reach), -1):
            for name, value in self.events[i].watch.items():
                seen.setdefault(name, value)
        return seen
