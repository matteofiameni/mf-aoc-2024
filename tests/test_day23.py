from aoc2024.days.day23 import DAY
from aoc2024.engine.day import solve

# Two triangles share the bb-cc link, a third holds two t computers and is counted once;
# the only clique of four has no t computer.
NETWORK = """\
ta-bb
bb-cc
cc-ta
tb-cc
tb-bb
dd-ee
ee-ff
ff-dd
dd-gg
gg-ee
gg-ff
tc-dd
tc-te
te-dd
"""


def test_answers() -> None:
    assert [solve(part, NETWORK).answer for part in DAY.parts] == [3, "dd,ee,ff,gg"]
