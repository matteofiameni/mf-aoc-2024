"""Flowcharts declared next to each solver.

A flowchart is a tree of steps, loops and branches that mirrors the structure of the
solver. The solver reports which node it is executing; tests check that every reported
node exists and that the sample reaches every node.
"""

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Literal

type Kind = Literal["step", "end"]


@dataclass(frozen=True, slots=True)
class Step:
    id: str
    label: str
    kind: Kind = "step"


@dataclass(frozen=True, slots=True)
class Loop:
    id: str
    label: str
    body: tuple["Node", ...]


@dataclass(frozen=True, slots=True)
class Branch:
    """A decision: the solver reports the branch node, then a node of one arm."""

    id: str
    label: str
    yes: tuple["Node", ...]
    no: tuple["Node", ...] = ()


type Node = Step | Loop | Branch


def end(id: str, label: str) -> Step:
    return Step(id, label, "end")


@dataclass(frozen=True, slots=True)
class Flow:
    body: tuple[Node, ...]
    ids: tuple[str, ...] = field(init=False)
    index: dict[str, int] = field(init=False)

    def __post_init__(self) -> None:
        ids = tuple(node.id for node, _ in walk(self.body))
        if len(set(ids)) != len(ids):
            raise ValueError(f"duplicate node ids in {ids}")
        object.__setattr__(self, "ids", ids)
        object.__setattr__(self, "index", {node: i for i, node in enumerate(ids)})


def walk(nodes: tuple[Node, ...], depth: int = 0) -> Iterator[tuple[Node, int]]:
    """Every node in reading order, with its nesting depth."""
    for node in nodes:
        yield node, depth
        match node:
            case Loop(body=body):
                yield from walk(body, depth + 1)
            case Branch(yes=yes, no=no):
                yield from walk(yes, depth + 1)
                yield from walk(no, depth + 1)
            case Step():
                pass
