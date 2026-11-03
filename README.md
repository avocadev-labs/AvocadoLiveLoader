# Avocado Live Loader

Lets the menu bar apps add a Max for Live device to Ableton Live: right-click the app's menu bar
item → **Max for Live** → device → **Add on New Track** / **Add on Selected Track**.

Live has no outside API for loading devices, so a tiny Remote Script runs inside Live and does it
through the Live Object Model (`song.create_midi_track` / `create_audio_track`, then
`browser.load_item`), all in one undo step.

```
menu bar app ──UDP JSON──▶ 127.0.0.1:47500 ──▶ AvocadoLoader (Live control surface) ──▶ browser.load_item
             ◀── reply ───
```

## Pieces

| Path | What |
| --- | --- |
| `catalog/m4l-devices.json` | The one device list: name, User Library path, `midi`/`audio`, hardware keys (MIDI Hub `StudioModel` raw values). Installed to `~/Library/Application Support/Avocado/`. |
| `RemoteScript/AvocadoLoader/` | The Remote Script. `protocol.py` (wire format), `browser_lookup.py` (path → browser item), `placement.py` (which track) are pure and tested; `surface.py` is the Live glue. |
| `Swift/LiveDeviceLoader.swift` | Client + menu builder. The apps compile it in from this repo (never copied). |

Apps using it: Rytm.app / Octatrack.app (USB Instrument Monitor, `showItemMenu`), Avocado MIDI Hub
(right-click on its menu bar item). DLG.app shows nothing: there is no Deluge device yet.

## Setup (once)

1. `./install.sh`
2. Restart Live → Settings → Link, Tempo & MIDI → a free Control Surface slot → **AvocadoLoader**
   (Input and Output stay None).

Without step 2 the apps say "Live didn't answer" and offer **Open in Live**, which opens the .amxd
file and lets Live put it on the selected track (no new track).

## Behaviour

- **New Track** creates a MIDI track (audio track for audio effects) right after the selected track.
- **Selected Track** refuses a MIDI effect on an audio/return/master track.
- Adding a device: add it to the catalog, run `./check.sh` and `./install.sh`. The apps re-read the
  catalog every time the menu opens.
