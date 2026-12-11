# 0002: The panel only shows and requests

## Status

Accepted

## Context

A signaller needs to see the layout and act on it: which routes are set, what each signal
shows, where the trains are, and why a request was refused. A web front end is the natural
way to show a schematic. But a front end that works out aspects or route availability for
itself is a second interlocking, untested by exploration, and the place a display could show
proceed when the interlocking says stop.

## Decision

- The panel is a small TypeScript front end, built with Vite and served locally by
  `signalbox panel LAYOUT` using the Python standard library's HTTP server. No hosting, no
  accounts.
- It talks to the same service functions as the command line through a small JSON API:
  read the state, request or cancel a route, step or run trains, inject a failure, load a
  trace.
- Everything it draws is a pure function of the state snapshot the interlocking returns. It
  never decides whether a route can be set or what a signal shows; a refused request shows the
  interlocking's reason.
- Counterexample traces from exploration open in the panel and replay step by step.

## Consequences

- The safety argument is unchanged: exploration and the checker cover the interlocking, and
  the panel's tests only have to show that what it draws equals the snapshot.
- Rendering is tested without a browser (Vitest on the drawing functions), and the JSON API is
  tested from Python; one optional browser smoke test (Playwright) covers the wiring.
- The front end adds a Node toolchain for building and testing the panel only; the
  interlocking and its checks stay pure Python with no runtime dependencies.
