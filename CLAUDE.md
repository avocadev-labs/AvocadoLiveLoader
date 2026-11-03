# CLAUDE.md — AvocadoLiveLoader

Coding guidelines: @~/private-projects/claude-infra/global/guidelines/python.md, @~/private-projects/claude-infra/global/guidelines/swift.md

An Ableton Live Remote Script (`AvocadoLoader`, UDP JSON on 127.0.0.1:47500) plus a shared Swift client that lets the
Avocado menu bar apps add catalog Max for Live devices to a new or selected Live track in one undo step. Stack: Python 3.11 (inside Live), Swift (compiled into the apps).

Team rules (clean code, structure, token efficiency, git workflow) come from the global `CLAUDE.md`; this file only adds
what is specific to this project.

## Branches

`main` only has `.gitignore` and lags far behind. Most advanced and INSTALLED: `live-loader` (eb1a7ee; worktree
`.claude/worktrees/loader`), unmerged, no remote. Until merged, app builds need `AVOCADO_LIVE_LOADER=<that worktree>`.
Related app branches live in other repos (MIDI Hub `live-devices`, USB Instrument Monitor `live-devices`).

## Commands (quiet variants — always use these)

| Task | Command |
|---|---|
| All checks (Python tests, Swift build, UDP test) | `./check.sh 2>&1 \| grep -E 'FAIL\|passed\|OK\|error'` |
| Python tests only | `python3 tests/run_python_tests.py 2>&1 \| tail -n 40` |
| Install Remote Script + catalog | `./install.sh` |

## Architecture (one line)

Apps send UDP JSON to the Remote Script (`protocol.py` wire format, `browser_lookup.py` path to browser item, `placement.py` which track, `surface.py` Live glue), which calls `song.create_*_track` and `browser.load_item`; the device list is `catalog/m4l-devices.json`.

## Where things live

```
RemoteScript/AvocadoLoader/   protocol.py, browser_lookup.py, placement.py (pure), surface.py (Live glue)
Swift/                        LiveDeviceLoader.swift (client + menu builder)
catalog/                      m4l-devices.json (-> ~/Library/Application Support/Avocado/)
tests/                        python/, swift/, fake_live.py, run_python_tests.py
check.sh  install.sh
```

## Conventions specific to this project

- The Remote Script runs on Live's Python 3.11. Only `surface.py` may import `Live`/`_Framework`; the rest stays pure and testable.
- Port 47500 (Avocado Bridge uses 47400-47471, AVO BOP 47480/47481).
- Swift client: Command Line Tools only, Swift 5 mode, `-warnings-as-errors`. Apps compile the file from `${AVOCADO_LIVE_LOADER:-~/github/AvocadoLiveLoader}`.
- New device: add it to the catalog, run `./check.sh` and `./install.sh`.

## Workflow

- Plan/decisions: `docs/PLAN.md` and `docs/DECISIONS.md` once created by /plan-project.

## Gotchas

- Live must be restarted after install and AvocadoLoader chosen in a Control Surface slot. Never GUI-script Settings; the user enables it.
- Without it the apps alert "Live didn't answer" and fall back to `open -a` (selected track only).
- Verified by tests and a fake Live only; not verified inside Live.
