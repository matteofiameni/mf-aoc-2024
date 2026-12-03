"""The panes of the dashboard. Each one draws from the cursor and nothing else."""

from dataclasses import dataclass

from rich.segment import Segment
from rich.style import Style
from rich.text import Text
from textual import events
from textual.geometry import Size
from textual.message import Message
from textual.scroll_view import ScrollView
from textual.strip import Strip
from textual.widget import Widget

from ..engine.flow import Branch, Flow, Loop, Node, Step, walk
from ..engine.source import Source
from ..engine.trace import Timeline
from .theme import AMBRA, ARDESIA, ARDESIA_60, ARDESIA_80, GHIACCIO, NEBBIA, ROSSO, group

# Lines longer than this wrap to the pane; shorter ones keep their columns, as grids need.
WRAP_OVER = 400

UNSEEN = Style(color=ARDESIA_60)
SEEN = Style(color=NEBBIA)
NOW = Style(color=ARDESIA, bgcolor=AMBRA, bold=True)
GUTTER = Style(color=ARDESIA_80)
GUTTER_NOW = Style(color=AMBRA, bold=True)


class InputView(ScrollView):
    """The input file as text: what the solver has read so far is bright, the span it
    looks at now is amber, the rest is dim."""

    can_focus = False

    def __init__(self, source: Source, timeline: Timeline, id: str | None = None) -> None:
        super().__init__(id=id)
        self.source = source
        self.timeline = timeline
        self.cursor = 0
        self.lengths = [len(line.value) for line in source.lines()]
        self.longest = max(self.lengths, default=0)
        self.wrap = self.longest > WRAP_OVER
        self.margin = len(str(len(self.lengths))) + 3
        self.rows: list[tuple[int, int, int]] = []
        self._layout(80)

    def _layout(self, width: int) -> None:
        """Splits lines into screen rows: (line, first column, last column)."""
        room = max(10, width - self.margin) if self.wrap else max(1, self.longest)
        rows: list[tuple[int, int, int]] = []
        for line, length in enumerate(self.lengths):
            for start in range(0, max(1, length), room):
                rows.append((line, start, min(length, start + room)))
        self.rows = rows
        self.virtual_size = Size(self.margin + (room if self.wrap else self.longest), len(rows))

    def on_resize(self, event: events.Resize) -> None:
        if self.wrap:
            self._layout(self.scrollable_content_region.width)
            self.follow()

    def show(self, cursor: int) -> None:
        self.cursor = cursor
        self.follow()
        places: list[str] = []
        for start, _ in self._spans()[:4]:
            line, column = self.source.where(start)
            places.append(f"{line + 1}:{column + 1}")
        self.border_subtitle = ("LOOKING AT " + "  ·  ".join(places)) if places else ""
        self.refresh()

    def _spans(self) -> list[tuple[int, int]]:
        if self.cursor == 0:
            return []
        return [(s.start, s.end) for s in self.timeline.events[self.cursor - 1].spans]

    def follow(self) -> None:
        """Keeps the first span of the current event in view, a third from the top."""
        spans = self._spans()
        if not spans:
            return
        line, column = self.source.where(spans[0][0])
        row = next(
            (
                i
                for i, (r, start, end) in enumerate(self.rows)
                if r == line and start <= column <= max(start, end - 1)
            ),
            None,
        )
        if row is None:
            return
        height = self.scrollable_content_region.height
        top = self.scroll_offset.y
        if not top + 1 <= row < top + height - 1:
            self.scroll_to(y=max(0, row - height // 3), animate=False)
        if not self.wrap:
            width = self.scrollable_content_region.width - self.margin
            left = self.scroll_offset.x
            if not left <= column < left + width:
                self.scroll_to(x=max(0, column - width // 3), animate=False)

    def render_line(self, y: int) -> Strip:
        width = self.scrollable_content_region.width
        row = self.scroll_offset.y + y
        if row >= len(self.rows):
            return Strip.blank(width)
        line, first, last = self.rows[row]
        base = self.source.starts[line]
        spans = self._spans()
        here = spans and any(start <= base + last and end > base + first for start, end in spans)
        number = (
            f"{line + 1:>{self.margin - 3}} │ " if first == 0 else " " * (self.margin - 2) + "┆ "
        )
        gutter = Segment(number, GUTTER_NOW if here else GUTTER)

        text = self.source.text
        seen = self.timeline.first
        segments: list[Segment] = []
        run_style: Style | None = None
        run = ""
        for offset in range(base + first, base + last):
            if any(start <= offset < end for start, end in spans):
                style = NOW
            elif seen[offset] < self.cursor:
                style = SEEN
            else:
                style = UNSEEN
            if style is not run_style and run:
                segments.append(Segment(run, run_style))
                run = ""
            run_style = style
            run += text[offset]
        if run:
            segments.append(Segment(run, run_style))
        body = Strip(segments)
        if not self.wrap:
            left = self.scroll_offset.x
            body = body.crop(left, left + width - self.margin)
        return Strip([gutter, *body]).extend_cell_length(width).crop(0, width)


@dataclass(frozen=True, slots=True)
class Row:
    rails: str
    glyph: str
    label: str
    node: int | None
    inner: tuple[int, ...] = ()
    """For a loop, the nodes inside it: the loop is reached and live through them."""


def flow_rows(flow: Flow) -> list[Row]:
    """The flowchart laid out as text rows, one per node plus connectors and arm labels."""
    rows: list[Row] = []

    def build(nodes: tuple[Node, ...], rails: str, top: bool) -> None:
        for i, node in enumerate(nodes):
            if top and i > 0:
                rows.append(Row(rails, "│", "", None))
            index = flow.index[node.id]
            match node:
                case Step(kind="end"):
                    rows.append(Row(rails, "■", node.label, index))
                case Step():
                    rows.append(Row(rails, "▪", node.label, index))
                case Loop(body=body):
                    inner = tuple(flow.index[item.id] for item, _ in walk(body))
                    rows.append(Row(rails, "↻", node.label, index, inner))
                    build(body, rails + "┆  ", False)
                case Branch(yes=yes, no=no):
                    rows.append(Row(rails, "◇", node.label, index))
                    rows.append(Row(rails + ("├─ " if no else "└─ "), "", "yes", None))
                    build(yes, rails + ("│    " if no else "     "), False)
                    if no:
                        rows.append(Row(rails + "└─ ", "", "no", None))
                        build(no, rails + "     ", False)

    build(flow.body, "", True)
    return rows


class FlowView(Widget):
    """The flowchart: the node running now is amber, nodes not reached yet are dim, and each
    node counts how many times it ran so far."""

    can_focus = False

    class Selected(Message):
        def __init__(self, node: int) -> None:
            super().__init__()
            self.node = node

    def __init__(self, flow: Flow, timeline: Timeline, id: str | None = None) -> None:
        super().__init__(id=id)
        self.load(flow, timeline)

    def load(self, flow: Flow, timeline: Timeline) -> None:
        """Shows another flowchart: selection and breakpoints belong to the old one."""
        self.flow = flow
        self.timeline = timeline
        self.rows = flow_rows(flow)
        self.cursor = 0
        self.selected = 0
        self.breakpoints: set[int] = set()
        self.styles.height = len(self.rows)

    def show(self, cursor: int) -> None:
        self.cursor = cursor
        self.refresh()

    def move(self, delta: int) -> None:
        nodes = [row.node for row in self.rows if row.node is not None]
        at = nodes.index(self.selected) if self.selected in nodes else 0
        self.selected = nodes[(at + delta) % len(nodes)]
        self.refresh()

    def on_click(self, event: events.Click) -> None:
        if 0 <= event.y < len(self.rows) and (node := self.rows[event.y].node) is not None:
            self.selected = node
            self.post_message(self.Selected(node))
            self.refresh()

    def render(self) -> Text:
        width = self.size.width
        current = self.timeline.events[self.cursor - 1].node if self.cursor else None
        at_end = self.cursor == len(self.timeline)

        def count(node: int) -> int:
            # At the end of a cut trace the counts come from the whole run, not the replay.
            return self.timeline.hits[node] if at_end else self.timeline.count(node, self.cursor)

        out = Text(no_wrap=True, overflow="crop")
        for i, row in enumerate(self.rows):
            if i:
                out.append("\n")
            if row.node is None:
                out.append("   " + row.rails + row.glyph, GUTTER)
                out.append(row.label, Style(color=ARDESIA_60, italic=True))
                continue
            node = row.node
            if row.inner:
                # A loop reports nothing itself: it counts as reached through its body.
                hits = ""
                reached = any(count(inner) for inner in row.inner)
                live = current in row.inner
            else:
                times = count(node)
                hits = f"×{group(times)}" if times else ""
                reached = times > 0
                live = node == current
            out.append("●" if node in self.breakpoints else " ", Style(color=ROSSO))
            out.append("›" if node == self.selected else " ", Style(color=AMBRA, bold=True))
            out.append(" " + row.rails, GUTTER)
            label = f"{row.glyph} {row.label}"
            room = max(1, width - 3 - len(row.rails) - len(hits) - 2)
            if len(label) > room:
                label = label[: room - 1] + "…"
            if live and not row.inner:
                out.append(
                    label.ljust(room) + "  " + hits, Style(color=ARDESIA, bgcolor=AMBRA, bold=True)
                )
                continue
            if live:
                style = Style(color=AMBRA, bold=True)
            elif reached:
                style = Style(color=GHIACCIO if row.glyph == "■" else NEBBIA)
            else:
                style = Style(color=ARDESIA_60)
            out.append(label.ljust(room), style)
            out.append("  " + hits, Style(color=ARDESIA_60))
        return out


class TimelineBar(Widget):
    """Transport and position: play state, speed, and a bar to click or drag."""

    class Seek(Message):
        def __init__(self, cursor: int) -> None:
            super().__init__()
            self.cursor = cursor

    def __init__(self, timeline: Timeline, id: str | None = None) -> None:
        super().__init__(id=id)
        self.timeline = timeline
        self.cursor = 0
        self.playing = False
        self.speed = 1

    def show(self, cursor: int, playing: bool, speed: int) -> None:
        self.cursor, self.playing, self.speed = cursor, playing, speed
        self.refresh()

    def _seek(self, x: int) -> None:
        width = max(1, self.size.width - 4)
        share = min(1.0, max(0.0, (x - 2) / width))
        self.post_message(self.Seek(round(share * len(self.timeline))))

    def on_click(self, event: events.Click) -> None:
        self._seek(event.x)

    def on_mouse_move(self, event: events.MouseMove) -> None:
        if event.button == 1:
            self._seek(event.x)

    def render(self) -> Text:
        width = self.size.width
        n = len(self.timeline)
        state = Text(
            " ▶ PLAYING " if self.playing else " ‖ PAUSED  ",
            Style(color=ARDESIA, bgcolor=AMBRA if self.playing else NEBBIA, bold=True),
        )
        info = Text(f"  {group(self.speed)} events/s", Style(color=ARDESIA_60))
        where = f"event {group(self.cursor)} of {group(n)}"
        if self.timeline.total > n:
            where += f"  ·  trace cut, the run had {group(self.timeline.total)}"
        right = Text(where + " ", Style(color=NEBBIA))
        gap = max(1, width - len(state) - len(info) - len(right))
        top = Text.assemble(state, info, " " * gap, right)
        inner = max(1, width - 4)
        filled = round(inner * self.cursor / n) if n else 0
        bar = Text("  ")
        bar.append("━" * filled, Style(color=AMBRA))
        bar.append("●" if filled < inner else "", Style(color=GHIACCIO, bold=True))
        bar.append("─" * max(0, inner - filled - 1), Style(color=ARDESIA_80))
        return Text("\n").join([top, bar])
