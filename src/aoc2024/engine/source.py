"""Puzzle input that remembers where every piece of text came from."""

import re
from bisect import bisect_right
from collections.abc import Iterator
from dataclasses import dataclass

_INT = re.compile(r"-?\d+")


@dataclass(frozen=True, slots=True)
class Span:
    """Half-open range of character offsets in the input."""

    start: int
    end: int


@dataclass(frozen=True, slots=True)
class Token[T]:
    """A value read from the input, with the span it was read from."""

    value: T
    span: Span


class Source:
    """The raw input text, with the offset where each line starts.

    Parsers read through it instead of splitting strings, so every value they produce can
    point back at the characters it came from.
    """

    def __init__(self, text: str) -> None:
        self.text = text
        self.starts = [0, *(i + 1 for i, char in enumerate(text) if char == "\n")]

    def lines(self) -> Iterator[Token[str]]:
        """Every line without its newline. A final empty line is not a line."""
        for row, start in enumerate(self.starts):
            end = self.starts[row + 1] - 1 if row + 1 < len(self.starts) else len(self.text)
            if start == end and row == len(self.starts) - 1:
                return
            yield Token(self.text[start:end], Span(start, end))

    def ints(self, span: Span) -> list[Token[int]]:
        """The integers inside a span, signed, in order."""
        return [
            Token(int(match.group()), Span(match.start(), match.end()))
            for match in _INT.finditer(self.text, span.start, span.end)
        ]

    def where(self, offset: int) -> tuple[int, int]:
        """Line and column of an offset, both from 0."""
        row = bisect_right(self.starts, offset) - 1
        return row, offset - self.starts[row]
