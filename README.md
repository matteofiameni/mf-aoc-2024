# mf-aoc-2024

Advent of Code 2024 solvers in Python, traced step by step and replayed on a terminal
dashboard.

Each solver reports what it is doing as it runs: the node of its flowchart, the part of
the input it is reading, and the values worth watching. Two hosts run the same solver
code. A command line discards the reports and prints the answers; a terminal dashboard
records them and replays the run like a debugger, with the input file on one side and the
flowchart on the other.

It is the third of a series, one year behind each time:
[mf-aoc-2026](https://github.com/matteofiameni/mf-aoc-2026) draws a 3D plant,
[mf-aoc-2025](https://github.com/matteofiameni/mf-aoc-2025) a 2D synoptic, and this one
works in text, the way the input arrives.

The goal is solvers whose execution can be read against their input. Out of scope:
benchmarking, downloading inputs, and distributing puzzle texts or personal inputs.

![Dashboard on the generated sample of day 3, part 2: the corrupted memory with the instruction being read highlighted, the flowchart of the scanner with the running node highlighted and a count on every node, the watched values, and the playback bar.](docs/day03.png)

## Requirements

- Python 3.13 or later
- [uv](https://docs.astral.sh/uv/)
- A terminal at least 120 columns wide, with true colour

```sh
uv sync
```

## Usage

| Command | Result |
| --- | --- |
| `uv run aoc solve <day>` | Solves a day from `input/NN.txt` and prints both answers |
| `uv run aoc show <day> [--part 2]` | Opens the dashboard on `input/NN.txt` |
| `uv run aoc show <day> --sample` | Opens the dashboard on a generated input |
| `uv run pytest` | Tests |
| `uv run ruff check src tests` and `uv run pyright` | Lint and strict type check |

`--input <file>` reads another file. `solve` prints one line per part, with the time of a
single run:

```text
Part 1: <answer>  (<time> ms)
Part 2: <answer>  (<time> ms)
```

Puzzle texts and inputs are not part of this repository, as
[requested by the author](https://adventofcode.com/about) of Advent of Code. Git ignores
`input/`. The screenshots use generated inputs.

### Dashboard

| Key | Action |
| --- | --- |
| `space` | Play or pause |
| `→` `←` | One event forward or back |
| `shift+→` `shift+←` | One hundredth of the run |
| `home` `end` | Start or end of the run |
| `+` `-` | Faster or slower |
| `↑` `↓` | Select a flowchart node, or click it |
| `n` `p` | Next or previous time the selected node runs |
| `b` | Breakpoint on the selected node: playback stops there |
| `tab` `1` `2` | Switch part |
| `?` | Help |
| `q` | Quit |

The input pane keeps the text the solver has read bright, shows the span it looks at now
in amber, and leaves the rest dim. Below it, `LOOKING AT` gives the line and column of
every span, including those out of view. The flowchart shows the running node in amber,
dims the nodes not reached yet, and counts how many times each node has run so far.

## Solutions

| Day | Title | Approach | Complexity |
| --- | --- | --- | --- |
| [1](src/aoc2024/days/day01.py) | Historian Hysteria | Sort both columns and pair them; part 2 counts the right column in a table | O(n log n) for n pairs |
| [2](src/aoc2024/days/day02.py) | Red-Nosed Reports | One pass per report; part 2 removes only the levels around the first fault | O(n) for n levels |
| [3](src/aoc2024/days/day03.py) | Mull It Over | A hand-made scanner instead of a regular expression, so each step can be shown | O(c) for c characters |

<table>
<tr>
<td width="50%"><img src="docs/day01.png" alt="Day 1, part 2, on a generated sample: the two columns of IDs with the one being read highlighted, and the flowchart of the count and the lookup."><br>1. Historian Hysteria</td>
<td width="50%"><img src="docs/day02.png" alt="Day 2, part 2, on a generated sample: the reports with the level being removed highlighted, and the flowchart of the dampener with its branches."><br>2. Red-Nosed Reports</td>
</tr>
</table>

## Architecture

There is no server and no network access. The command line and the dashboard run in the
same Python process; the dashboard is built with [Textual](https://textual.textualize.io).

```mermaid
flowchart LR
  accTitle: Runtime flow of a day
  accDescr: Both hosts read the input into a Source and run the solver. The command line passes a tracer that discards everything. The dashboard passes a recorder and indexes the recorded events; a cursor selects what each pane shows.
  F[input/NN.txt] --> S[Source: text and line offsets]
  S --> P[Solver]
  P -->|NullTracer| T[Terminal: answers]
  P -->|Recorder| R[Events, node counts, answer]
  R --> I[Timeline index]
  I --> V[Input pane]
  I --> W[Flowchart and watch]
  C[Cursor: playback, seek, breakpoints] --> V
  C --> W
```

| Path | Responsibility | Depends on |
| --- | --- | --- |
| `src/aoc2024/engine/source.py` | Input text with line offsets; tokens that remember their span | Nothing |
| `src/aoc2024/engine/flow.py` | Flowcharts as trees of steps, loops and branches | Nothing |
| `src/aoc2024/engine/trace.py` | `Tracer` contract, `NullTracer`, `Recorder`, `Timeline` index | `flow`, `source` |
| `src/aoc2024/engine/day.py` | `Day` and `Part`, and the two ways to run a part | The modules above |
| `src/aoc2024/days` | One module per day: solver, flowchart, generated sample; the registry | `engine` |
| `src/aoc2024/cli.py` | Command line host | `days`, `engine` |
| `src/aoc2024/tui` | Dashboard host, brand theme and panes | `days`, `engine`, Textual |

### Contracts

- **`Tracer.at(node, *spans, **watch)`** is the only call a solver makes to be observed. A
  solver does not import the dashboard.
- **`Flow`** is declared next to the solver and mirrors its structure. Node ids are unique;
  a loop reports nothing itself and counts as reached through its body.
- **`Part`** groups the goal, the flowchart and the solver; **`Day`** adds a seeded sample.

### Design decisions

| Decision | Instead of | Reason | Accepted cost |
| --- | --- | --- | --- |
| A tracer passed to the solver | Generators, as in 2025 and 2026 | Works through recursion and helper functions without `yield from` everywhere | One call per event, also on the command line, where it does nothing |
| Flowcharts declared and checked by tests | Control-flow graphs extracted from the code | Readable charts at the level of the idea; tests keep them true to the code | A chart can be coarser than the code it describes |
| Parsers keep character offsets | Splitting strings | The dashboard can point at the exact characters behind every value | Slightly more code in each parser |
| Recording stops at 400 000 events | Recording everything | Memory stays bounded on brute-force days; answers and node counts stay exact | The replay of a very long run ends early, and says so |
| A terminal dashboard | A web page | The input is text, and the whole project stays in Python | Fonts belong to the terminal; the brand shows through colour and layout |

### Quality attributes

| Attribute | How it is achieved | How it is checked |
| --- | --- | --- |
| Correctness | Answers checked against the ones accepted by Advent of Code | Tests on own data; `uv run aoc solve` on your input |
| Faithful charts | Every reported node exists, and every node runs on the sample | `tests/test_days.py` |
| Determinism | Samples come from a seeded generator | Tests compare the recorded run with the plain one |
| Privacy | Inputs stay in `input/`, ignored by Git; no network calls | Screenshots use generated samples |
| Type safety | Pyright in strict mode | `uv run pyright` |

## Limitations

- Days 4 to 25 are not solved yet.
- Recording runs before the dashboard opens, so a long run delays it.
- The dashboard has no automated visual tests; its controls were exercised with Textual's
  test pilot during development.
- Colours assume a dark terminal with true colour.

## Development

To add a day:

1. Create `src/aoc2024/days/dayNN.py` with the solver, a `Flow` per part, a `sample()` and
   a `DAY`.
2. Register it in `src/aoc2024/days/__init__.py`.
3. Add its own test data to `tests/test_days.py` and run `uv run pytest`.

## Maintainer

[Matteo Fiameni](https://matteofiameni.com). Report problems through the repository's
issues.

Designed and directed by Matteo Fiameni. The code was developed with AI agents.

## License

[MIT](LICENSE) © 2024 Matteo Fiameni.
