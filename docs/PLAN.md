# Plan

Signalbox is built in sessions, each with a clear success test. Later sessions build on
earlier ones, and no layer starts until the one below passes its gates.

## The safety rules

These are checked in every explored state:

1. No two trains occupy one section.
2. No points move while their section is occupied, or while a set route locks them.
3. No two conflicting routes are set at the same time.
4. A signal shows proceed only if its route is set and locked, every section on it is clear,
   and every points on it is detected in the route's position.
5. A route is released only behind the train that used it, section by section, or after the
   approach-locking time when the signal is put back with a train approaching.
6. Any failure (a track circuit, a points detector, a signal lamp) leaves the system safer,
   never less safe: a failed track circuit shows occupied, a points that loses detection
   cannot be used, and a failed signal shows stop.

## How correctness is proven

- **Exhaustive exploration** of every reachable state on small layouts (up to 8 signals,
  2 trains and 1 failure), breadth first, so the first violation is a shortest trace.
- **An independent checker** reads only the layout and the event log and re-derives every
  rule, without importing the interlocking.
- **Hand-made route tables** for standard layouts: a simple junction, a double junction, a
  crossover and a terminus. Generated routes and conflicts must match them exactly.
- **Planted bugs.** Deliberately broken interlockings that the checks must catch.

## The numbers

- **Routes:** generated route tables match the hand-made tables for every standard layout;
  conflicts are symmetric, and every route conflicts with itself.
- **Safety:** zero violations of rules 1 to 6 in every reachable state of every standard
  layout with up to 2 trains and 1 failure, with the number of states stated.
- **Teeth:** at least 12 planted bugs in the interlocking, each caught by exploration with its
  shortest trace, and two in the panel, caught by its tests:
  1. trailing points not checked on a route;
  2. a conflict missed when two routes need the same points in different positions;
  3. a signal cleared before its route is locked;
  4. a signal cleared over an occupied section;
  5. points allowed to move under an occupied section;
  6. points allowed to move under a locked route;
  7. a whole route released when the train enters it, not as it passes;
  8. approach locking skipped when a signal is put back with a train approaching;
  9. a failed track circuit shown as clear;
  10. a points that lost detection still used in a route;
  11. a failed signal lamp shown as proceed;
  12. a train allowed to pass a signal at stop without being stopped.
  13. the panel showing a signal at proceed from its own guess (for example as soon as a
      route is requested) rather than from the interlocking's state;
  14. the panel showing a refused route as set.
- **Timetables:** a day's timetable on a 200-signal layout runs with no conflict and no
  safety violation, with throughput reported against the timetable.
- **Panel:** what the panel shows matches the interlocking's state on every step of every
  standard scenario and every counterexample trace; the panel decides nothing about safety.

## Sessions

| # | Session | Success |
|---|---|---|
| 1 | Layouts and routes: the layout format and validation, route finding with facing and trailing points, conflicts, and hand-made route tables for the standard layouts | Generated routes and conflicts match every hand-made table; bugs 1 and 2 caught |
| 2 | Interlocking: route setting and locking, points locking and detection, signal aspects, sectional route release and approach locking | Every rule holds on every scripted scenario of the standard layouts; bugs 3, 6, 7 and 8 caught by the scenarios |
| 3 | Trains: discrete-event train movement, track circuits, drivers obeying aspects, and the event log | Every run of the standard layouts replays from its seed; the log reproduces every state |
| 4 | Exhaustive exploration: the state space of interlocking and trains, breadth first, every rule in every state, shortest traces | Zero violations on every standard layout with up to 2 trains, states counted; bugs 3 to 8 and 12 caught with shortest traces |
| 5 | Failures: track circuits, points detection and signal lamps failing, added to exploration | Zero violations with up to 1 failure; bugs 9 to 11 caught |
| 6 | The independent checker and the planted-bug suite in CI | The checker agrees with exploration on every state and catches every planted bug, without importing the interlocking |
| 7 | Timetables and scale: a timetable runner on a 200-signal layout, a command line, and benchmarks | The day's timetable runs conflict-free within budget; benchmarks fail the build on regression |
| 8 | The signaller's panel: a small web front end, served locally, showing the layout as a schematic with live aspects, routes and trains; the signaller sets and cancels routes by clicking entrance and exit signals, steps or runs trains, injects failures, and replays any counterexample trace from exploration step by step | Every aspect, route and occupancy the panel shows equals the interlocking's state on every step of every standard scenario; a refused request shows the interlocking's reason; bugs 13 and 14 caught |

## Out of scope

Real signalling standards' certification, train dynamics beyond simple running times, radio
signalling (ETCS levels 2 and 3), and a hosted web application: the panel runs locally, has
no accounts, and is a view and a control surface, never a second interlocking. The hours go
to exploration and the checker.
