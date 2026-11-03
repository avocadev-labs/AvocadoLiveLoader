# Avocado Live Loader

Live Remote Script + shared Swift client that loads catalog Max for Live devices from the menu bar
apps. Read README.md for the design.

| Task | Command |
| --- | --- |
| All checks (Python tests, Swift build with warnings-as-errors, UDP test) | `./check.sh 2>&1 \| grep -E 'FAIL\|passed\|OK\|error'` |
| Install Remote Script + catalog | `./install.sh` |

## Conventions
- The Remote Script runs on Live's own Python 3.11. Only `surface.py` may import `Live`/`_Framework`;
  everything else stays pure so `tests/run_python_tests.py` runs without Live.
- Port 47500 (Avocado Bridge uses 47400–47471, AVO BOP 47480/47481).
- Swift client: Command Line Tools only, Swift 5 mode, `-warnings-as-errors` (the MIDI Hub build demands it).
- Apps compile `Swift/LiveDeviceLoader.swift` from `${AVOCADO_LIVE_LOADER:-~/github/AvocadoLiveLoader}`.
- Never GUI-script Live's Settings; the user enables the control surface.
