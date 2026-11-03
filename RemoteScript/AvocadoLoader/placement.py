"""Decides which track a device lands on, kept free of Live so it can be tested."""

from dataclasses import dataclass


class PlacementError(ValueError):
    """The requested track can't take this kind of device."""


@dataclass(frozen=True)
class Placement:
    create: bool
    index: int = -1


def plan_placement(target, kind, selected_index, selected_has_midi_input, track_count):
    """Chooses the track for a load.

    target: "new" (fresh track next to the selected one) or "selected".
    kind: "midi" or "audio" device.
    selected_index: index of the selected track in song.tracks, or None for return/master tracks.
    selected_has_midi_input: whether the selected track takes MIDI (MIDI effects need it).
    track_count: len(song.tracks).
    Returns a Placement; raises PlacementError when the selected track can't take the device.
    """
    if target == "new":
        return Placement(create=True, index=track_count if selected_index is None else selected_index + 1)
    if kind == "midi" and not selected_has_midi_input:
        raise PlacementError("The selected track is not a MIDI track. Use 'New Track' or select a MIDI track.")
    return Placement(create=False)
