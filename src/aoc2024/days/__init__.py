"""Registry: the only list of solved days."""

from ..engine.day import Day
from . import day01, day02, day03

DAYS: dict[int, Day] = {day.number: day for day in (day01.DAY, day02.DAY, day03.DAY)}
