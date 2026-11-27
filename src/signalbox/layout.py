"""The track layout: sections, connections, points and signals, loaded from JSON and validated.

Every section is a stretch of track with two ends, "a" and "b". Ends are joined either by a
plain connection, or by a set of points, which joins a toe end to a normal and a reverse end.
An end joined to nothing is a buffer stop. A signal stands at one end of a section and faces
trains travelling towards that end: a signal at ("T1", "b") is for trains running from T1's
"a" end to its "b" end, and protects whatever lies beyond.

    {
      "sections": ["T1", "T2", "T3", "T4"],
      "connections": [{"ends": [["T1", "b"], ["T2", "a"]]}],
      "points": [{"id": "P1", "toe": ["T2", "b"], "normal": ["T3", "a"],
                  "reverse": ["T4", "a"]}],
      "signals": [{"id": "S1", "at": ["T1", "b"]}]
    }
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

End = tuple[str, str]
ENDS = ("a", "b")


class LayoutError(ValueError):
    """The data cannot be read as a layout at all."""


class Leg(Enum):
    TOE = "toe"
    NORMAL = "normal"
    REVERSE = "reverse"


@dataclass(frozen=True)
class Points:
    id: str
    toe: End
    normal: End
    reverse: End


@dataclass(frozen=True)
class Signal:
    id: str
    at: End


@dataclass(frozen=True)
class Problem:
    element: str
    message: str

    def __str__(self) -> str:
        return f"{self.element}: {self.message}"


@dataclass(frozen=True)
class Layout:
    sections: tuple[str, ...]
    connections: tuple[tuple[End, End], ...]
    points: tuple[Points, ...]
    signals: tuple[Signal, ...]

    def joined_to(self, end: End) -> End | tuple[Points, Leg] | None:
        """What an end is joined to: another end, a leg of a points, or None (a buffer stop)."""
        for x, y in self.connections:
            if x == end:
                return y
            if y == end:
                return x
        for p in self.points:
            for leg in Leg:
                if getattr(p, leg.value) == end:
                    return (p, leg)
        return None

    def signal_at(self, end: End) -> Signal | None:
        for s in self.signals:
            if s.at == end:
                return s
        return None


def other_end(end: End) -> End:
    """The far end of the same section."""
    return (end[0], "b" if end[1] == "a" else "a")


def _end(value: Any, where: str) -> End:
    if (
        isinstance(value, list)
        and len(value) == 2
        and isinstance(value[0], str)
        and value[1] in ENDS
    ):
        return (value[0], value[1])
    raise LayoutError(f"{where}: an end must be [section, 'a' or 'b'], found {value!r}")


def load(data: Any) -> Layout:
    """Read a layout from its JSON form. Raises LayoutError if it is not shaped like one;
    whether it makes sense is for validate()."""
    if not isinstance(data, dict):
        raise LayoutError("a layout must be an object")
    sections = data.get("sections", [])
    if not isinstance(sections, list) or not all(isinstance(s, str) for s in sections):
        raise LayoutError("sections must be a list of names")
    connections = []
    for i, c in enumerate(data.get("connections", [])):
        ends = c.get("ends") if isinstance(c, dict) else None
        if not isinstance(ends, list) or len(ends) != 2:
            raise LayoutError(f"connections[{i}]: ends must be two ends")
        connections.append((_end(ends[0], f"connections[{i}]"), _end(ends[1], f"connections[{i}]")))
    points = []
    for i, p in enumerate(data.get("points", [])):
        if not isinstance(p, dict) or not isinstance(p.get("id"), str):
            raise LayoutError(f"points[{i}]: a points needs a string id")
        legs = [_end(p.get(leg.value), f"points {p['id']}") for leg in Leg]
        points.append(Points(p["id"], legs[0], legs[1], legs[2]))
    signals = []
    for i, s in enumerate(data.get("signals", [])):
        if not isinstance(s, dict) or not isinstance(s.get("id"), str):
            raise LayoutError(f"signals[{i}]: a signal needs a string id")
        signals.append(Signal(s["id"], _end(s.get("at"), f"signal {s['id']}")))
    return Layout(tuple(sections), tuple(connections), tuple(points), tuple(signals))


def validate(layout: Layout) -> list[Problem]:
    """Every problem with the layout, each naming its element. An empty list means valid."""
    problems: list[Problem] = []
    known = set(layout.sections)
    for name in sorted({n for n in layout.sections if layout.sections.count(n) > 1}):
        problems.append(Problem(f"section {name}", "is listed more than once"))

    uses: dict[End, list[str]] = {}
    for i, (x, y) in enumerate(layout.connections):
        name = f"connection {i + 1}"
        for end in (x, y):
            uses.setdefault(end, []).append(name)
        if x[0] == y[0]:
            problems.append(Problem(name, f"joins section {x[0]} to itself"))
    for p in layout.points:
        legs = [p.toe, p.normal, p.reverse]
        for end in legs:
            uses.setdefault(end, []).append(f"points {p.id}")
        if len({e[0] for e in legs}) != 3:
            problems.append(Problem(f"points {p.id}", "its three legs must be three sections"))
    for end, users in sorted(uses.items()):
        if end[0] not in known:
            for user in sorted(set(users)):
                problems.append(Problem(user, f"names unknown section {end[0]}"))
        elif len(users) > 1:
            problems.append(
                Problem(f"end {end[0]}.{end[1]}", f"is joined more than once ({', '.join(users)})")
            )

    seen: dict[End, str] = {}
    ids = [s.id for s in layout.signals]
    for signal_id in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(Problem(f"signal {signal_id}", "the id is used by more than one signal"))
    for s in layout.signals:
        if s.at[0] not in known:
            problems.append(Problem(f"signal {s.id}", f"stands on unknown section {s.at[0]}"))
        elif s.at in seen:
            problems.append(Problem(f"signal {s.id}", f"shares its place with signal {seen[s.at]}"))
        else:
            seen[s.at] = s.id
    return problems
