# 0001: Safety is proven by exhaustive exploration

## Status

Accepted

## Context

An interlocking fails in rare interleavings: a route released one event too early, a points
moved in the moment between a train leaving one section and occupying the next, a signal
cleared just before a track circuit drops. Random simulation rarely hits these, and a test
suite only covers the interleavings someone wrote down.

There is no off-the-shelf interlocking to compare against. The safety rules themselves are
the reference: no two trains in one section, no points moved under a train or a locked route,
never two conflicting routes set, never a proceed aspect over an occupied or unlocked route.

## Decision

- The interlocking, trains and failures are modelled as a state machine with discrete events.
  On small layouts, every reachable state is explored, breadth first, and every safety rule is
  checked in every state. The first violation found is therefore a shortest trace.
- Exploration uses the real interlocking code, not a separate model of it.
- An independent checker re-derives every rule from the layout and the event log alone, and
  never imports the interlocking.
- Every claim is stated with its bound: the layout, the number of trains and failures, and
  the number of states explored.

## Consequences

- A safety rule broken anywhere in a small layout's state space is found, with a replayable
  trace, not hoped against.
- State spaces grow fast; layouts are kept small for exhaustive runs, and larger layouts are
  covered by seeded random runs and the checker, stated separately.
- The rules must be written precisely enough to check in a single state, which forces every
  ambiguity in them to be settled in writing.
