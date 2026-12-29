# PodLite v5

[PodLite](../README.md) | [AgileSpec](../../../README.md)

As a listener, I want to resume an episode from my saved position.

## Project Specs

- [backlog.md](AgileSpec/project/backlog.md)
- [definition-of-done.md](AgileSpec/project/definition-of-done.md)
- [architecture.md](AgileSpec/project/architecture.md)
- [ui.md](AgileSpec/project/ui.md)
- [database.md](AgileSpec/project/database.md)

## Story 5: Resume Playback

PodLite saves progress every 10 seconds during playback, on pause and
after a seek, even while paused. Reopen an episode and press Play to
continue. Resuming requires a stream that supports seeking.

- [acceptance.md](AgileSpec/stories/story5/acceptance.md) covers normal and edge cases.
- [design.md](AgileSpec/stories/story5/design.md) explains how the player sends events to Python.
- [view.md](AgileSpec/stories/story5/view.md) describes the controls and error messages.
- [tables.md](AgileSpec/stories/story5/tables.md) defines playback storage.

## Consolidation

The project specs now describe how each player handles events independently,
how the timeline restores progress and how SQLite ties progress to a
subscription. The consolidation was approved and Story 5 is marked
complete in [the backlog](AgileSpec/project/backlog.md).

## Run

From the repository root:

```bash
cd examples/podlite/podlite-v5
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m streamlit run app.py --server.port 8505
```

Each version uses its own local database. On a fresh installation,
subscribe to a podcast before trying playback.

## Tests

From the same directory, run the Python suite with pytest and the player
tests with Node.js. The player tests use Node's built-in test runner.

```bash
python -m pytest
node --test tests/player.test.mjs
```
