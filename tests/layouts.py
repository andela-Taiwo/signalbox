"""Small layouts shared by the tests."""

from typing import Any

# A simple junction, in both directions:
#
#   (buffer) T1 ==S1=> T2 =P1=> normal T3 ==S3 (buffer)
#                          \=> reverse T4 ==S4 (buffer)
#
# S1 faces trains running towards T2. S3 and S4 stand at the junction ends of T3 and T4 and
# face trains running back towards T2 and T1.
JUNCTION: dict[str, Any] = {
    "sections": ["T1", "T2", "T3", "T4"],
    "connections": [{"ends": [["T1", "b"], ["T2", "a"]]}],
    "points": [{"id": "P1", "toe": ["T2", "b"], "normal": ["T3", "a"], "reverse": ["T4", "a"]}],
    "signals": [
        {"id": "S1", "at": ["T1", "b"]},
        {"id": "S3", "at": ["T3", "a"]},
        {"id": "S4", "at": ["T4", "a"]},
    ],
}
