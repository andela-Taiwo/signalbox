"""Routes and conflicts: the junction's route table by hand, and properties of lines."""

import copy

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from signalbox.layout import load, validate
from signalbox.routes import BUFFER, Route, RouteError, all_routes, conflict, routes_from
from tests.layouts import JUNCTION

SETTINGS = settings(max_examples=200, deadline=None, derandomize=True)


def test_the_junction_route_table_matches_the_one_worked_by_hand() -> None:
    assert all_routes(load(JUNCTION)) == [
        # S1 faces the points: one route per position, each to the buffer stop beyond.
        Route("S1", BUFFER, ("T2", "T3"), (("P1", "normal"),)),
        Route("S1", BUFFER, ("T2", "T4"), (("P1", "reverse"),)),
        # S3 and S4 trail through the points, which must lie their way.
        Route("S3", BUFFER, ("T2", "T1"), (("P1", "normal"),)),
        Route("S4", BUFFER, ("T2", "T1"), (("P1", "reverse"),)),
    ]


def test_trailing_points_are_needed_too() -> None:
    s4 = routes_from(load(JUNCTION), "S4")[0]
    assert s4.position("P1") == "reverse"
    assert s4.position("P9") is None


def test_the_junction_conflicts() -> None:
    layout = load(JUNCTION)
    to_t3, to_t4 = routes_from(layout, "S1")
    from_t3 = routes_from(layout, "S3")[0]
    from_t4 = routes_from(layout, "S4")[0]
    assert conflict(to_t3, to_t4)  # T2 shared, and P1 needed both ways
    assert conflict(to_t3, from_t3)  # head on through T2 and T3
    assert conflict(from_t3, from_t4)  # both need T2
    for route in (to_t3, to_t4, from_t3, from_t4):
        assert conflict(route, route)


def test_routes_that_only_disagree_about_points_conflict() -> None:
    a = Route("A", "B", ("T1",), (("P1", "normal"),))
    b = Route("C", "D", ("T9",), (("P1", "reverse"),))
    c = Route("E", "F", ("T8",), (("P1", "normal"),))
    assert conflict(a, b) and conflict(b, a)
    assert not conflict(a, c)


def test_a_signal_facing_the_other_way_is_passed() -> None:
    # On a plain line T1 - T2 - T3 with S1 facing towards T3 and S2 at T2's far end facing back,
    # the route from S1 runs past S2 to the buffer stop beyond T3.
    data = {
        "sections": ["T1", "T2", "T3"],
        "connections": [{"ends": [["T1", "b"], ["T2", "a"]]}, {"ends": [["T2", "b"], ["T3", "a"]]}],
        "signals": [{"id": "S1", "at": ["T1", "b"]}, {"id": "S2", "at": ["T3", "a"]}],
    }
    layout = load(data)
    assert validate(layout) == []
    assert routes_from(layout, "S1") == [Route("S1", BUFFER, ("T2", "T3"))]
    assert routes_from(layout, "S2") == [Route("S2", BUFFER, ("T2", "T1"))]


def test_a_balloon_loop_ends_at_the_signal_facing_back_into_the_junction() -> None:
    data = copy.deepcopy(JUNCTION)
    data["connections"].append({"ends": [["T3", "b"], ["T4", "b"]]})
    to_t3 = routes_from(load(data), "S1")[0]
    assert to_t3 == Route("S1", "S4", ("T2", "T3", "T4"), (("P1", "normal"),))


def test_a_loop_without_a_signal_is_refused() -> None:
    data = copy.deepcopy(JUNCTION)
    data["connections"].append({"ends": [["T3", "b"], ["T4", "b"]]})
    data["signals"] = data["signals"][:1]
    with pytest.raises(RouteError, match="loop at T2"):
        routes_from(load(data), "S1")


@st.composite
def plain_lines(draw: st.DrawFn) -> tuple[dict[str, object], list[int]]:
    """A straight line of sections with signals facing one way at some section ends."""
    n = draw(st.integers(min_value=2, max_value=12))
    sections = [f"T{i}" for i in range(1, n + 1)]
    with_signal = sorted(draw(st.sets(st.integers(1, n), min_size=1)))
    data = {
        "sections": sections,
        "connections": [
            {"ends": [[sections[i], "b"], [sections[i + 1], "a"]]} for i in range(n - 1)
        ],
        "signals": [{"id": f"S{i}", "at": [f"T{i}", "b"]} for i in with_signal],
    }
    return data, with_signal


@SETTINGS
@given(plain_lines())
def test_on_a_plain_line_each_signal_routes_to_the_next(
    line: tuple[dict[str, object], list[int]],
) -> None:
    data, with_signal = line
    layout = load(data)
    assert validate(layout) == []
    routes = all_routes(layout)
    assert [r.entrance for r in routes] == [f"S{i}" for i in with_signal]
    for here, nxt in zip(with_signal, [*with_signal[1:], None], strict=True):
        route = routes_from(layout, f"S{here}")[0]
        last = nxt if nxt is not None else len(data["sections"])  # type: ignore[arg-type]
        assert route.exit == (f"S{nxt}" if nxt is not None else BUFFER)
        assert route.sections == tuple(f"T{i}" for i in range(here + 1, last + 1))
        assert route.points == ()
    # Routes on a line in one direction never overlap, so none conflicts with another.
    for i, a in enumerate(routes):
        for b in routes[i + 1 :]:
            assert not conflict(a, b)
