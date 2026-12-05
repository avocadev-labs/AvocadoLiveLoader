# Avocado Live Loader

Lets the Avocado menu bar apps add a Max for Live device to Ableton Live: right-click the app's menu bar item, then
**Max for Live**, the device, and **Add on New Track** or **Add on Selected Track**.

Live has no outside API for loading devices, so a small Remote Script (`AvocadoLoader`) runs inside Live, listens on
UDP 127.0.0.1:47500 and loads the device through the Live Object Model in one undo step. A shared Swift client
(`Swift/LiveDeviceLoader.swift`) is compiled into the apps; the device list is `catalog/m4l-devices.json`.

**Status:** work in progress. The code is on branch `live-loader` (`main` only has `.gitignore`). Installed; tested with
Python tests and a fake Live, not yet verified inside Live.

## Build and install (on `live-loader`)

    ./check.sh      # Python tests, Swift build with warnings as errors, UDP test
    ./install.sh    # Remote Script -> User Library/Remote Scripts, catalog -> ~/Library/Application Support/Avocado

Then restart Live and pick **AvocadoLoader** in a Control Surface slot (Settings, Link/Tempo/MIDI).

## Requirements

- macOS, Ableton Live with Max for Live (Remote Script runs on Live's Python 3.11), Xcode command line tools.
- Without the Control Surface slot the apps show "Live didn't answer" and offer **Open in Live**.
