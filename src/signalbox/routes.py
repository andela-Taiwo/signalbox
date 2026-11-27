"""Routes: from each signal, every way forward to the next signal or a buffer stop.

A route starts at a signal and runs into the track beyond it, section by section, in the
signal's direction. It ends at the first signal facing the same way, or at a buffer stop.
Running through a points from its toe (facing) splits into two routes, one per position.
Running into a points from its normal or reverse leg (trailing) is only possible with the
points lying that way, so the route needs that position too. A signal facing the other way is
passed without stopping.

Two routes conflict if they share a section, or need any points in different positions.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from signalbox.layout import End, Layout, Leg, Points, other_end

BUFFER = "buffer stop"


class RouteError(ValueError):
    """The layout lets a route run round a loop without meeting a signal."""


@dataclass(frozen=True)
class Route:
    entrance: str
    exit: str
    sections: tuple[str, ...]
    points: tuple[tuple[str, str], ...] = field(default=())

    @property
    def name(self) -> str:
        return f"{self.entrance}->{self.exit}"

    def position(self, points_id: str) -> str | None:
        return dict(self.points).get(points_id)


def _next_end(layout: Layout, leaving: End) -> tuple[End | None, tuple[str, str] | None, list[End]]:
    """Where a train leaving a section by this end goes next: the end it enters by (or None
    at a buffer stop), the points position a trailing move needs, and, at a facing points, the
    entry ends of both ways forward."""
    joined = layout.joined_to(leaving)
    if joined is None:
        return None, None, []
    if isinstance(joined[0], Points):
        points, leg = joined[0], joined[1]
        assert isinstance(leg, Leg)
        if leg is Leg.TOE:
            return None, None, [points.normal, points.reverse]
        return points.toe, (points.id, leg.value), []
    assert isinstance(joined[0], str) and isinstance(joined[1], str)
    return (joined[0], joined[1]), None, []


def routes_from(layout: Layout, entrance: str) -> list[Route]:
    """Every route from one signal, in a fixed order: normal before reverse at each points."""
    signal = next(s for s in layout.signals if s.id == entrance)
    found: list[Route] = []

    def walk(leaving: End, sections: list[str], needs: list[tuple[str, str]]) -> None:
        entered, trailing, facing = _next_end(layout, leaving)
        if facing:
            points = next(p for p in layout.points if p.toe == leaving)
            for position, entry in (("normal", facing[0]), ("reverse", facing[1])):
                enter(entry, sections, [*needs, (points.id, position)])
            return
        if entered is None:
            found.append(Route(entrance, BUFFER, tuple(sections), tuple(sorted(needs))))
            return
        enter(entered, sections, [*needs, trailing] if trailing else needs)

    def enter(entered: End, sections: list[str], needs: list[tuple[str, str]]) -> None:
        if entered[0] in sections:
            raise RouteError(f"a route from {entrance} runs round a loop at {entered[0]}")
        far = other_end(entered)
        on_route = [*sections, entered[0]]
        stop = layout.signal_at(far)
        if stop is not None:
            found.append(Route(entrance, stop.id, tuple(on_route), tuple(sorted(needs))))
            return
        walk(far, on_route, needs)

    walk(signal.at, [], [])
    return found


def all_routes(layout: Layout) -> list[Route]:
    """Every route from every signal, signal by signal in layout order."""
    return [r for s in layout.signals for r in routes_from(layout, s.id)]


def conflict(first: Route, second: Route) -> bool:
    """Whether two routes may not be set together."""
    if set(first.sections) & set(second.sections):
        return True
    theirs = dict(second.points)
    return any(theirs.get(p, position) != position for p, position in first.points)
