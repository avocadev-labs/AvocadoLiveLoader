# CLAUDE.md — AvocadoLiveLoader

An Ableton Live Remote Script (`AvocadoLoader`) plus a shared Swift client that let the Avocado menu bar apps add a
catalog Max for Live device to a new or the selected Live track in one undo step. Apps send one UDP JSON datagram to
127.0.0.1:47500, and the script loads the device through the Live Object Model (`browser.load_item`).

Team rules come from the global `CLAUDE.md`; this file only adds what is specific to this project.

## Branches

`main` only has `.gitignore`. The code is on `live-loader` (pushed to origin, unmerged; local worktree
`.claude/worktrees/loader`), which also carries a short CLAUDE.md of its own. Run every command below on `live-loader`.

## Commands

| Task | Command |
|---|---|
| All checks (Python tests, Swift build with warnings as errors, UDP round trip) | `./check.sh 2>&1 \| grep -E 'FAIL\|failed\|passed\|OK\|error'` |
| Python tests only | `python3 tests/run_python_tests.py 2>&1 \| tail -n 5` |
| Lint (CI only; `pipx` is not installed locally) | `pipx run ruff check RemoteScript tests && pipx run ruff format --check RemoteScript tests` |
| Install Remote Script + catalog into Live's User Library | `./install.sh` |

CI (`.github/workflows/ci.yml`, macos-15, Python 3.11) runs the lint, then `./check.sh`. The first Swift build is slow
(cold module cache); run `check.sh` in the background.

## Structure

```
RemoteScript/AvocadoLoader/  __init__.py (create_instance), surface.py (Live glue: socket + track/browser calls)
                             protocol.py (wire format), browser_lookup.py (path -> browser item), placement.py (which track)
Swift/LiveDeviceLoader.swift catalog decoding, UDP client, NSMenu builder; compiled into the apps, never copied
catalog/m4l-devices.json     the one device list (name, kind midi/audio, hardware keys, User Library path)
tests/python/                unittest tests for the pure modules; fakes.py stands in for Live's browser nodes
tests/swift/main.swift       plain test executable (no XCTest) with a check() helper
tests/fake_live.py           UDP server using the real protocol module, for the Swift round-trip test
check.sh, install.sh         zsh, set -euo pipefail, paths from ${0:A:h}
```

## Conventions

- The Remote Script runs on Live's Python 3.11. Only `surface.py` imports `Live`/`_Framework`; everything else stays
  pure so the tests run without Live.
- Docstrings: purpose line, then one line per parameter, then `Returns ...; raises ...`.
- Value types are `@dataclass(frozen=True)`; domain errors subclass `ValueError` (`ProtocolError`, `PlacementError`).
- Tunables are module constants (`PORT`, `SEARCH_NODE_BUDGET`, `MAX_REQUESTS_PER_TICK`); comments say *why*.
- Ruff: line length 120, target py311, rules E F W I B (`pyproject.toml`).
- Swift: Command Line Tools only, Swift 5 mode, `-warnings-as-errors`, target arm64 macOS 14.
- New device: add it to the catalog, run `./check.sh`, then `./install.sh`. Apps re-read the catalog on every menu open.

## Gotchas

- After `./install.sh`, Live must be restarted and AvocadoLoader picked in a Control Surface slot by the user. Never
  GUI-script Live's Settings.
- Without that slot the apps say "Live didn't answer" and offer Open in Live (selected track only).
- `install.sh` reads `libraryRoot` from the catalog and fails if the User Library is not there.
- Tested with unit tests and a fake Live only; not yet verified inside Live.
