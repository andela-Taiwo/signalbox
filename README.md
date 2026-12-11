# Signalbox

Railway interlocking and signalling, proven safe by exhaustive exploration. An interlocking
is the safety logic between a signaller and the track: it only lets a signal show proceed when
the route beyond it is set, locked and clear, so two trains can never be given conflicting
routes, and points can never move under a train. Signalbox builds that logic from a track
layout, runs trains over it, and proves its safety rules hold in every state it can reach.

> **Status: foundation only.** The project layout, tooling, the track layout model with its
> validation, and route finding with route conflicts exist and are tested. Route setting and
> locking, train movement, exhaustive exploration, faults, timetables and the
> signaller's panel are not built yet.
> See [the plan](docs/PLAN.md).

## What it will do

- **Read** a track layout: sections, points, signals and buffer stops, as JSON.
- **Find routes** from each signal to the next, the points positions each needs, and which
  routes conflict.
- **Interlock:** set and lock routes, lock points, clear signals only when safe, and release
  each section as the train passes.
- **Run trains** over the layout as discrete events, with track circuits that show occupancy.
- **Prove** the safety rules in every reachable state of small layouts, and give the shortest
  trace to any state that breaks one.
- **Fail safe** when track circuits, points or signals fail.
- **Timetable:** run a day's timetable on a large layout, conflict-free, and measure it.
- **Show it:** a signaller's panel in the browser, served locally: the layout as a schematic
  with live aspects, routes and trains, routes set by clicking signals, and counterexample
  traces replayed step by step. The panel only shows and requests; the interlocking decides.

## How it is proven

- **Exhaustive exploration.** On small layouts every reachable state of interlocking, trains
  and failures is visited, and every safety rule is checked in every one. A broken rule comes
  back as the shortest sequence of events that breaks it, which replays.
- **An independent checker** reads only the layout and the event log and re-derives every
  rule, without importing the interlocking.
- **Hand-made route tables.** For standard layouts (a junction, a crossover, a terminus), the
  routes and conflicts are written out by hand and the generated ones must match.
- **Planted bugs.** Deliberately broken interlockings that the checks must catch.

## What exists today

| Module | What it does |
|---|---|
| `signalbox.layout` | The track layout loaded from JSON: sections with two ends, plain connections, points with toe, normal and reverse legs, and signals facing one direction; validation that names every problem |
| `signalbox.routes` | Every route from each signal to the next signal or a buffer stop, with its sections and the points positions it needs (facing and trailing), and whether two routes conflict |

## Quickstart

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
make setup   # install locked dependencies
make check   # lint, format check, type check and tests
make help    # list every target
```

## Layout

```
src/signalbox/  # the interlocking
tests/          # unit and property tests
docs/PLAN.md    # what is being built, in order, and the numbers it is held to
docs/adr/       # architecture decision records
```

## Licence

MIT. See [LICENSE](LICENSE).
