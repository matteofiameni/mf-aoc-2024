"""Registry: the only list of solved days."""

from importlib import import_module

from ..engine.day import Day

# Every module days/dayNN.py exports DAY; the registry imports them in order.
DAYS: dict[int, Day] = {
    day.number: day for day in (import_module(f"{__name__}.day{n:02d}").DAY for n in range(1, 26))
}
