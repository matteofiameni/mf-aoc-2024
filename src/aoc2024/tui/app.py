"""The dashboard: input on the left, flowchart and watch on the right, transport below."""

from typing import ClassVar

from rich.style import Style
from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Footer, Static

from ..engine.day import Answer, Day, record
from ..engine.flow import walk
from ..engine.source import Source
from ..engine.trace import Timeline
from .theme import AMBRA, ARDESIA, ARDESIA_60, GHIACCIO, NEBBIA, THEME, VERDE, group
from .widgets import FlowView, InputView, TimelineBar

SPEEDS = (1, 2, 5, 10, 20, 50, 100, 200, 500, 1_000, 2_000, 5_000, 10_000, 50_000, 200_000)
FPS = 30

HELP = """\
[b]Playback[/b]
  space        play or pause
  → / ←        one event forward or back
  shift+→ / ←  one hundredth of the run
  home / end   start or end of the run
  + / -        faster or slower

[b]Flowchart[/b]
  ↑ / ↓        select a node (or click it)
  n / p        next or previous time the selected node runs
  b            breakpoint on the selected node: playback stops there

[b]Other[/b]
  tab, 1, 2    switch part
  ?            this help
  q            quit
"""


class Help(ModalScreen[None]):
    BINDINGS: ClassVar[list[BindingType]] = [Binding("escape,question_mark,q", "dismiss", "Close")]

    def compose(self) -> ComposeResult:
        yield Static(HELP, id="help")


class Dashboard(App[None]):
    CSS_PATH = "dashboard.tcss"
    TITLE = "mf-aoc-2024"
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("space", "play", "Play/Pause"),
        Binding("right", "step(1)", "Step", show=False),
        Binding("left", "step(-1)", "Back", show=False),
        Binding("shift+right", "jump(1)", "Jump", show=False),
        Binding("shift+left", "jump(-1)", "Jump back", show=False),
        Binding("home", "go(0)", "Start", show=False),
        Binding("end", "go(-1)", "End", show=False),
        Binding("plus,equals_sign", "speed(1)", "Faster"),
        Binding("minus", "speed(-1)", "Slower"),
        Binding("down,j", "select(1)", "Node", show=False),
        Binding("up,k", "select(-1)", "Node", show=False),
        Binding("n", "hit(1)", "Next hit"),
        Binding("p", "hit(-1)", "Prev hit", show=False),
        Binding("b", "breakpoint", "Breakpoint"),
        Binding("tab", "part(0)", "Part", priority=True),
        Binding("1", "part(1)", "Part 1", show=False),
        Binding("2", "part(2)", "Part 2", show=False),
        Binding("question_mark", "help", "Help"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, day: Day, text: str, origin: str, part: int = 1) -> None:
        super().__init__()
        self.day = day
        self.text = text
        self.origin = origin
        self.source = Source(text)
        self.part = part
        self.cursor = 0
        self.playing = False
        self.carry = 0.0
        self._load()

    def _load(self) -> None:
        part = self.day.parts[self.part - 1]
        self.flow = part.flow
        self.goal = part.goal
        answer, recorder = record(part, self.text)
        self.answer: Answer = answer
        self.timeline = Timeline(recorder, len(self.text))
        # About a minute for the whole run at the starting speed.
        wanted = len(self.timeline) / 60
        self.speed = next((s for s in SPEEDS if s >= wanted), SPEEDS[-1])

    def compose(self) -> ComposeResult:
        with Horizontal(id="bar"):
            yield Static(id="brand")
            yield Static(id="status")
        with Horizontal(id="main"):
            yield InputView(self.source, self.timeline, id="input")
            with Vertical(id="side"):
                yield Static(id="goal")
                with VerticalScroll(id="flowbox", can_focus=False):
                    yield FlowView(self.flow, self.timeline, id="flow")
                yield Static(id="watch")
        yield TimelineBar(self.timeline, id="timeline")
        yield Footer()

    def on_mount(self) -> None:
        self.register_theme(THEME)
        self.theme = THEME.name
        self.set_interval(1 / FPS, self._tick)
        self._titles()
        self._draw()

    def _titles(self) -> None:
        lines = len(self.source.starts) - (1 if self.text.endswith("\n") else 0)
        self.query_one("#input").border_title = f"INPUT · {self.origin} · {group(lines)} lines"
        self.query_one("#flowbox").border_title = f"FLOW · PART {self.part}"
        self.query_one("#watch").border_title = "WATCH"
        brand = Text()
        brand.append(" MF ", Style(color=ARDESIA, bgcolor=AMBRA, bold=True))
        brand.append("  mf-aoc-2024  ", Style(color=ARDESIA, bold=True))
        brand.append(f"Day {self.day.number:02d} · {self.day.title}", Style(color=ARDESIA))
        self.query_one("#brand", Static).update(brand)
        goal = Text("GOAL  ", Style(color=ARDESIA_60, bold=True))
        goal.append(self.goal, Style(color=NEBBIA))
        self.query_one("#goal", Static).update(goal)

    # Drawing ---------------------------------------------------------------------------

    def _draw(self) -> None:
        self.query_one(InputView).show(self.cursor)
        self.query_one(FlowView).show(self.cursor)
        self.query_one(TimelineBar).show(self.cursor, self.playing, self.speed)
        self._status()
        self._watch()

    def _status(self) -> None:
        done = self.cursor == len(self.timeline)
        status = Text(justify="right")
        if done:
            status.append(f" PART {self.part} ", Style(color=ARDESIA, bold=True))
            status.append(
                f" ANSWER {group(self.answer)} ", Style(color=GHIACCIO, bgcolor=VERDE, bold=True)
            )
        else:
            status.append(
                f" PART {self.part} · {'RUNNING' if self.playing else 'PAUSED'} ",
                Style(color=ARDESIA, bold=True),
            )
        self.query_one("#status", Static).update(status)

    def _watch(self) -> None:
        out = Text()
        if self.cursor:
            event = self.timeline.events[self.cursor - 1]
            out.append("NOW  ", Style(color=ARDESIA_60, bold=True))
            out.append(self._label(event.node) + "\n", Style(color=AMBRA, bold=True))
            for name, value in self.timeline.watch(self.cursor).items():
                fresh = name in event.watch
                # No-break spaces keep a name and its grouped value on one line.
                nb = "\u00a0"
                out.append(name.replace("_", nb) + nb, Style(color=ARDESIA_60))
                value_style = Style(color=GHIACCIO if fresh else NEBBIA, bold=fresh)
                out.append(group(value).replace(" ", nb), value_style)
                out.append("    ")
        else:
            out.append("Press space to run, or → to take one step.", Style(color=ARDESIA_60))
        self.query_one("#watch", Static).update(out)

    def _label(self, node: int) -> str:
        for item, _ in walk(self.flow.body):
            if self.flow.index[item.id] == node:
                return item.label
        return ""

    # Playback --------------------------------------------------------------------------

    def _go(self, cursor: int) -> None:
        self.cursor = max(0, min(len(self.timeline), cursor))
        if self.cursor == len(self.timeline):
            self.playing = False
        self._draw()

    def _tick(self) -> None:
        if not self.playing:
            return
        self.carry += self.speed / FPS
        steps = int(self.carry)
        if steps == 0:
            return
        self.carry -= steps
        target = self.cursor + steps
        flow = self.query_one(FlowView)
        if flow.breakpoints:
            stop = self.timeline.next_hit(flow.breakpoints, self.cursor)
            if stop is not None and stop <= target:
                target = stop
                self.playing = False
                self.carry = 0
        self._go(target)

    def action_play(self) -> None:
        if self.cursor == len(self.timeline):
            self.cursor = 0
        self.playing = not self.playing
        self.carry = 0
        self._draw()

    def action_step(self, delta: int) -> None:
        self.playing = False
        self._go(self.cursor + delta)

    def action_jump(self, direction: int) -> None:
        self._go(self.cursor + direction * max(1, len(self.timeline) // 100))

    def action_go(self, where: int) -> None:
        self.playing = False
        self._go(len(self.timeline) if where < 0 else where)

    def action_speed(self, delta: int) -> None:
        at = SPEEDS.index(self.speed) if self.speed in SPEEDS else 0
        self.speed = SPEEDS[max(0, min(len(SPEEDS) - 1, at + delta))]
        self._draw()

    def action_select(self, delta: int) -> None:
        self.query_one(FlowView).move(delta)

    def action_hit(self, direction: int) -> None:
        flow = self.query_one(FlowView)
        find = self.timeline.next_hit if direction > 0 else self.timeline.previous_hit
        target = find({flow.selected}, self.cursor)
        if target is None:
            when = "again" if direction > 0 else "before this point"
            self.notify(f"“{self._label(flow.selected)}” does not run {when}.", timeout=3)
            return
        self.playing = False
        self._go(target)

    def action_breakpoint(self) -> None:
        flow = self.query_one(FlowView)
        flow.breakpoints ^= {flow.selected}
        flow.refresh()

    def action_part(self, number: int) -> None:
        """Switches to part `number`, or to the other part when it is 0."""
        wanted = number or (2 if self.part == 1 else 1)
        if wanted == self.part or wanted > len(self.day.parts):
            return
        self.part = wanted
        self.playing = False
        self.cursor = 0
        self._load()
        self.query_one(InputView).timeline = self.timeline
        self.query_one(FlowView).load(self.flow, self.timeline)
        self.query_one(TimelineBar).timeline = self.timeline
        self._titles()
        self._draw()

    def action_help(self) -> None:
        self.push_screen(Help())

    def on_timeline_bar_seek(self, message: TimelineBar.Seek) -> None:
        self.playing = False
        self._go(message.cursor)
