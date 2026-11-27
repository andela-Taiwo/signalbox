"""The layout model: the junction is valid, and each kind of mistake is named."""

import copy
import json
from typing import Any

import pytest

from signalbox.layout import LayoutError, Leg, Points, load, other_end, validate
from tests.layouts import JUNCTION


def problems_of(data: dict[str, Any]) -> list[str]:
    return [str(p) for p in validate(load(data))]


def test_the_junction_is_valid() -> None:
    assert problems_of(JUNCTION) == []


def test_a_layout_survives_a_round_trip_through_json() -> None:
    assert load(json.loads(json.dumps(JUNCTION))) == load(JUNCTION)


def test_what_each_end_is_joined_to() -> None:
    layout = load(JUNCTION)
    assert layout.joined_to(("T1", "b")) == ("T2", "a")
    assert layout.joined_to(("T2", "a")) == ("T1", "b")
    joined = layout.joined_to(("T4", "a"))
    assert isinstance(joined, tuple) and isinstance(joined[0], Points)
    assert (joined[0].id, joined[1]) == ("P1", Leg.REVERSE)
    assert layout.joined_to(("T1", "a")) is None  # a buffer stop
    assert other_end(("T2", "a")) == ("T2", "b")


def test_signals_are_found_by_where_they_stand() -> None:
    layout = load(JUNCTION)
    s1 = layout.signal_at(("T1", "b"))
    assert s1 is not None and s1.id == "S1"
    assert layout.signal_at(("T1", "a")) is None


def test_an_end_joined_twice() -> None:
    data = copy.deepcopy(JUNCTION)
    data["connections"].append({"ends": [["T2", "b"], ["T3", "b"]]})
    assert "end T2.b: is joined more than once (connection 2, points P1)" in problems_of(data)


def test_unknown_sections_are_named_by_whoever_uses_them() -> None:
    data = copy.deepcopy(JUNCTION)
    data["points"][0]["reverse"] = ["T9", "a"]
    data["signals"][0]["at"] = ["T8", "b"]
    found = problems_of(data)
    assert "points P1: names unknown section T9" in found
    assert "signal S1: stands on unknown section T8" in found


def test_a_points_whose_legs_are_not_three_sections() -> None:
    data = copy.deepcopy(JUNCTION)
    data["points"][0]["reverse"] = ["T3", "b"]
    assert "points P1: its three legs must be three sections" in problems_of(data)


def test_a_connection_from_a_section_to_itself() -> None:
    data = copy.deepcopy(JUNCTION)
    data["connections"].append({"ends": [["T1", "a"], ["T1", "a"]]})
    assert "connection 2: joins section T1 to itself" in problems_of(data)


def test_two_signals_in_one_place_and_a_repeated_id() -> None:
    data = copy.deepcopy(JUNCTION)
    data["signals"].append({"id": "S1", "at": ["T1", "b"]})
    found = problems_of(data)
    assert "signal S1: the id is used by more than one signal" in found
    assert "signal S1: shares its place with signal S1" in found


def test_a_section_listed_twice() -> None:
    data = copy.deepcopy(JUNCTION)
    data["sections"].append("T2")
    assert "section T2: is listed more than once" in problems_of(data)


@pytest.mark.parametrize(
    "data",
    [
        [],
        {"sections": "T1"},
        {"connections": [{"ends": [["T1", "c"], ["T2", "a"]]}]},
        {"points": [{"toe": ["T1", "a"]}]},
        {"signals": [{"id": "S1", "at": "T1"}]},
    ],
)
def test_data_that_is_not_shaped_like_a_layout_is_refused(data: Any) -> None:
    with pytest.raises(LayoutError):
        load(data)
