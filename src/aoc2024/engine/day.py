"""The contract between a day and the hosts that run it."""

import time
from collections.abc import Callable
from dataclasses import dataclass

from .flow import Flow
from .source import Source
from .trace import NullTracer, Recorder, Tracer

type Answer = int | str
type Solver = Callable[[Source, Tracer], Answer]


@dataclass(frozen=True, slots=True)
class Part:
    goal: str
    flow: Flow
    solve: Solver


@dataclass(frozen=True, slots=True)
class Day:
    number: int
    title: str
    parts: tuple[Part, ...]
    sample: Callable[[], str]
    """A generated input of the same shape as the real one, for tests and screenshots."""


@dataclass(frozen=True, slots=True)
class Run:
    answer: Answer
    seconds: float


def solve(part: Part, text: str) -> Run:
    """Runs a part without tracing, as fast as the solver goes."""
    source = Source(text)
    start = time.perf_counter()
    answer = part.solve(source, NullTracer())
    return Run(answer, time.perf_counter() - start)


def record(part: Part, text: str, limit: int = 400_000) -> tuple[Answer, Recorder]:
    """Runs a part and keeps what it reports."""
    recorder = Recorder(part.flow, limit)
    answer = part.solve(Source(text), recorder)
    return answer, recorder
