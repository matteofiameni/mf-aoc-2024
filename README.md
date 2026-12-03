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
| `tab` `1` `2` | Switch part (day 25 has one) |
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
| [4](src/aoc2024/days/day04.py) | Ceres Search | Read outwards from every first letter in eight directions; part 2 checks both diagonals around each centre | O(c) for c cells |
| [5](src/aoc2024/days/day05.py) | Print Queue | Check every ordered pair against the rules; part 2 ranks each page by the rules that put others before it | O(k²) per update of k pages |
| [6](src/aoc2024/days/day06.py) | Guard Gallivant | Walk the route; part 2 tries a wall on each cell of it and jumps from wall to wall to detect a loop | O(r · w log w) for r route cells and w walls |
| [7](src/aoc2024/days/day07.py) | Bridge Repair | Undo the operators from the last number back to the first, pruning on divisibility and suffixes | O(3ⁿ) worst case, far less in practice |
| [8](src/aoc2024/days/day08.py) | Resonant Collinearity | For each pair of same-frequency antennas, step along their line | O(a² · s) for a antennas and side s |
| [9](src/aoc2024/days/day09.py) | Disk Fragmenter | Two pointers for blocks; part 2 keeps free gaps in one heap per size | O(b) and O(f log f) for b blocks and f files |
| [10](src/aoc2024/days/day10.py) | Hoof It | Count paths level by level from each trailhead: reachable summits and distinct trails at once | O(c) per trailhead |
| [11](src/aoc2024/days/day11.py) | Plutonian Pebbles | Count stones by engraving instead of listing them | O(b · d) for b blinks and d distinct engravings |
| [12](src/aoc2024/days/day12.py) | Garden Groups | Flood fill each region; a side starts where a fence does not continue from its neighbour | O(c) for c cells |
| [13](src/aoc2024/days/day13.py) | Claw Contraption | Solve each 2×2 linear system exactly with Cramer's rule | O(1) per machine |
| [14](src/aoc2024/days/day14.py) | Restroom Redoubt | Positions are linear modulo the floor size; the picture is the first second with no overlap | O(r · t) for r robots and t seconds |
| [15](src/aoc2024/days/day15.py) | Warehouse Woes | Collect everything a push touches, in waves, then move it all or nothing | O(m · k) for m moves and k boxes pushed |
| [16](src/aoc2024/days/day16.py) | Reindeer Maze | Dijkstra over tile and facing; part 2 meets a forward and a backward search at the best score | O(s log s) for s states |
| [17](src/aoc2024/days/day17.py) | Chronospatial Computer | Interpret the 3-bit machine; part 2 rebuilds register A three bits at a time from the last output | O(8 · p) candidates for p outputs, per survivor |
| [18](src/aoc2024/days/day18.py) | RAM Run | Breadth-first search; part 2 bisects on the number of fallen bytes | O(c log b) for c cells and b bytes |
| [19](src/aoc2024/days/day19.py) | Linen Layout | Count tilings from the end of each design backwards | O(l · t) per design of length l and t towels |
| [20](src/aoc2024/days/day20.py) | Race Condition | Number the single track, then count shortcuts within the cheat radius, one row of the diamond at a time | O(t · r²) for t track cells and radius r |
| [21](src/aoc2024/days/day21.py) | Keypad Conundrum | The cost of a move is what the keypads above it pay, memoised per keypad level | O(k² · d) for k keys and d levels |
| [22](src/aoc2024/days/day22.py) | Monkey Market | Run every buyer's generator at once, in lanes of one big integer; sum prices per change pattern | O(s · b) for s steps and b buyers |
| [23](src/aoc2024/days/day23.py) | LAN Party | Triangles through the t computers; Bron–Kerbosch with a pivot and a bound for the largest clique | Exponential worst case |
| [24](src/aoc2024/days/day24.py) | Crossed Wires | Simulate the gates; part 2 marks the wires that break the rules of a ripple-carry adder | O(g²) for g gates |
| [25](src/aoc2024/days/day25.py) | Code Chronicle | Schematics become bit masks; a key fits a lock when the masks share no bit | O(l · k) for l locks and k keys |

Each screenshot is taken halfway through a run on the day's generated sample. Day 3 is at the top of this page.

<table>
<tr>
<td width="33%"><img src="docs/day01.png" alt="Day 1, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>1. Historian Hysteria</td>
<td width="33%"><img src="docs/day02.png" alt="Day 2, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>2. Red-Nosed Reports</td>
<td width="33%"><img src="docs/day04.png" alt="Day 4, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>4. Ceres Search</td>
</tr>
<tr>
<td width="33%"><img src="docs/day05.png" alt="Day 5, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>5. Print Queue</td>
<td width="33%"><img src="docs/day06.png" alt="Day 6, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>6. Guard Gallivant</td>
<td width="33%"><img src="docs/day07.png" alt="Day 7, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>7. Bridge Repair</td>
</tr>
<tr>
<td width="33%"><img src="docs/day08.png" alt="Day 8, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>8. Resonant Collinearity</td>
<td width="33%"><img src="docs/day09.png" alt="Day 9, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>9. Disk Fragmenter</td>
<td width="33%"><img src="docs/day10.png" alt="Day 10, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>10. Hoof It</td>
</tr>
<tr>
<td width="33%"><img src="docs/day11.png" alt="Day 11, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>11. Plutonian Pebbles</td>
<td width="33%"><img src="docs/day12.png" alt="Day 12, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>12. Garden Groups</td>
<td width="33%"><img src="docs/day13.png" alt="Day 13, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>13. Claw Contraption</td>
</tr>
<tr>
<td width="33%"><img src="docs/day14.png" alt="Day 14, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>14. Restroom Redoubt</td>
<td width="33%"><img src="docs/day15.png" alt="Day 15, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>15. Warehouse Woes</td>
<td width="33%"><img src="docs/day16.png" alt="Day 16, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>16. Reindeer Maze</td>
</tr>
<tr>
<td width="33%"><img src="docs/day17.png" alt="Day 17, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>17. Chronospatial Computer</td>
<td width="33%"><img src="docs/day18.png" alt="Day 18, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>18. RAM Run</td>
<td width="33%"><img src="docs/day19.png" alt="Day 19, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>19. Linen Layout</td>
</tr>
<tr>
<td width="33%"><img src="docs/day20.png" alt="Day 20, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>20. Race Condition</td>
<td width="33%"><img src="docs/day21.png" alt="Day 21, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>21. Keypad Conundrum</td>
<td width="33%"><img src="docs/day22.png" alt="Day 22, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>22. Monkey Market</td>
</tr>
<tr>
<td width="33%"><img src="docs/day23.png" alt="Day 23, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>23. LAN Party</td>
<td width="33%"><img src="docs/day24.png" alt="Day 24, part 2, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>24. Crossed Wires</td>
<td width="33%"><img src="docs/day25.png" alt="Day 25, part 1, halfway through a generated sample: the input with the characters being read highlighted, and the flowchart with the running node."><br>25. Code Chronicle</td>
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
| Correctness | Answers checked against the ones accepted by Advent of Code, 50 stars | Tests on own data; `uv run aoc solve` on your input |
| Faithful charts | Every reported node exists, and every node runs on the sample | `tests/test_days.py` |
| Speed | Every day solves in under 2 s on a laptop (estimate from development runs) | `uv run aoc solve <day>` prints the time |
| Determinism | Samples come from a seeded generator | Tests compare the recorded run with the plain one |
| Privacy | Inputs stay in `input/`, ignored by Git; no network calls | Screenshots use generated samples |
| Type safety | Pyright in strict mode | `uv run pyright` |

## Limitations

- Recording runs before the dashboard opens, so a long run delays it.
- Some events carry no span: values that never appear in the input, such as the engravings
  of day 11 after the first blink or the buyers stepped together on day 22.
- A few solvers rely on properties every real input has and the puzzle does not state: on
  day 5 every pair of pages in an update has a rule; on day 24 the circuit is a ripple-carry
  adder.
- Constants of the puzzle that do not fit a small sample are derived from the input: the
  floor of day 14 and the grid of day 18 from the largest coordinate, and the bytes of
  day 18, part 1, in proportion to the grid (1024 on 71×71).
- The dashboard has no automated visual tests; its controls were exercised with Textual's
  test pilot during development.
- Colours assume a dark terminal with true colour.

## Development

To add a day:

1. Create `src/aoc2024/days/dayNN.py` with the solver, a `Flow` per part, a `sample()` and
   a `DAY`.
2. Add its number to the range in `src/aoc2024/days/__init__.py`.
3. Add `tests/test_dayNN.py` with its own data and run `uv run pytest`; `tests/test_days.py`
   checks the sample and the chart of every registered day.

## Maintainer

[Matteo Fiameni](https://matteofiameni.com). Report problems through the repository's
issues.

Designed and directed by Matteo Fiameni. The code was developed with AI agents.

## License

[MIT](LICENSE) © 2024 Matteo Fiameni.
