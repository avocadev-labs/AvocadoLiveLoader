"""The control surface Live runs: receives load requests and drives the browser."""

import socket

import Live
from _Framework.ControlSurface import ControlSurface

from .browser_lookup import find_item
from .placement import PlacementError, plan_placement
from .protocol import PORT, ProtocolError, encode_reply, parse_request

# Datagrams handled per display tick (Live calls update_display about ten times a second).
MAX_REQUESTS_PER_TICK = 8


class LoadError(Exception):
    """A load that can't go ahead; the message is shown to the user."""


class AvocadoLoader(ControlSurface):
    """Loads User Library devices on request from the Avocado menu bar apps."""

    def __init__(self, c_instance):
        super().__init__(c_instance)
        self._socket = self._open_socket()

    def disconnect(self):
        if self._socket is not None:
            self._socket.close()
            self._socket = None
        super().disconnect()

    def update_display(self):
        super().update_display()
        if self._socket is None:
            return
        for _ in range(MAX_REQUESTS_PER_TICK):
            try:
                datagram, sender = self._socket.recvfrom(4096)
            except BlockingIOError:
                return
            except OSError as error:
                self.log_message("AvocadoLoader: receive failed: %s" % error)
                return
            self._socket.sendto(self._answer(datagram), sender)

    def _open_socket(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.bind(("127.0.0.1", PORT))
        except OSError as error:
            # A second instance in another control surface slot: the first one serves the apps.
            self.log_message("AvocadoLoader: port %d unavailable: %s" % (PORT, error))
            sock.close()
            return None
        sock.setblocking(False)
        self.log_message("AvocadoLoader: listening on 127.0.0.1:%d" % PORT)
        return sock

    def _answer(self, datagram):
        try:
            request = parse_request(datagram)
        except ProtocolError as error:
            return encode_reply("", False, str(error))
        if request.op == "ping":
            return encode_reply(request.id, True, "AvocadoLoader ready")
        try:
            return encode_reply(request.id, True, self._load(request))
        except (LoadError, PlacementError) as error:
            return encode_reply(request.id, False, str(error))
        except Exception as error:  # Live API errors surface as RuntimeError and friends.
            self.log_message("AvocadoLoader: load %s failed: %s" % (request.path, error))
            return encode_reply(request.id, False, "Live refused: %s" % error)

    def _load(self, request):
        browser = Live.Application.get_application().browser
        item = find_item(browser.user_library, request.path)
        if item is None:
            raise LoadError("Not found in the User Library: %s" % request.path)
        song = self.song()
        # One undo step, so a single Cmd-Z removes both the new track and the device.
        song.begin_undo_step()
        try:
            track = self._target_track(song, request)
            song.view.selected_track = track
            browser.load_item(item)
        finally:
            song.end_undo_step()
        return "Loaded %s on %s" % (item.name, track.name)

    def _target_track(self, song, request):
        tracks = list(song.tracks)
        selected = song.view.selected_track
        selected_index = tracks.index(selected) if selected in tracks else None
        placement = plan_placement(request.target, request.kind, selected_index, selected.has_midi_input, len(tracks))
        if not placement.create:
            return selected
        create = song.create_midi_track if request.kind == "midi" else song.create_audio_track
        created = create(placement.index)
        # Live 11+ returns the track; older versions return None, the track is still at index.
        return created if created is not None else song.tracks[placement.index]
