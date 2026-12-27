"""Runs inside Live. Tells Third Hand which keys are down on the keyboard that is chosen as Input for AbletonOSC in Live's settings.

Live plays every note as before and passes it on here as well. Third Hand needs it for a keyboard that Windows gives to one program only.
Live's own scripts for hardware ask for notes the same way: ableton/v2/control_surface/control_surface.py, _do_install_forwarding.
"""

import time

try:  # Inside Live these files are a package.
    from .stagerig_live import plain, song_of
except ImportError:
    from stagerig_live import plain, song_of

DRUMS = 9    # Channel 10, as players count. Its notes are no chord.
AGAIN = 0.3  # Seconds until the last word comes once more, in case its packet was lost
ANEW = 2     # Seconds until Live is asked again what a track can hear


class Keys:
    def __init__(self, manager, say, faults):
        self.manager, self.say, self.faults = manager, say, faults
        self.down, self.again, self.works = set(), None, False
        self.offers, self.next = None, 0
        try:
            import Live
            self.forward, self.build = Live.MidiMap.forward_midi_note, manager.build_midi_map
            manager.add_received_midi_listener(self._heard)
            manager.build_midi_map = self._map
            self.works = True
        except Exception:
            faults.note()  # Then the small keyboard on the phone needs one that the PC hears by itself.

    def handlers(self):
        return {}

    def can(self):
        return ["keys"] if self.works else []

    def step(self):
        if self.again is not None and time.perf_counter() >= self.again:
            self.say("/stagerig/keys", *sorted(self.down))
            self.again = None

    def inputs(self):
        """The names of what a track can hear, or None where Live doesn't say. It offers only the inputs whose Track switch is on in its
        settings, so no controller that just starts clips."""
        if time.perf_counter() >= self.next:
            self.next = time.perf_counter() + ANEW
            self.offers = None
            try:
                for track in song_of(self.manager).tracks:
                    if track.has_midi_input:
                        kinds = track.available_input_routing_types
                        self.offers = [plain(kind.display_name) for kind in kinds if kind.attached_object is None]
                        break
            except Exception:
                self.faults.note()
                self.next = float("inf")  # This Live can't say it, so nobody asks again.
        return self.offers

    def clear(self):
        """Nobody may ever say that these keys went up: Panic, or another keyboard is chosen."""
        if self.down:
            self.down.clear()
            self._tell()

    def close(self):
        if self.works:
            self.works = False
            del self.manager.build_midi_map
            self.manager.remove_received_midi_listener(self._heard)

    def _map(self, handle):
        """Live asks what goes where, at first and whenever that changes. AbletonOSC answers, then we do."""
        self.build(handle)
        try:
            self.clear()
            script = self.manager._c_instance.handle()
            for channel in range(16):
                for note in range(128 if channel != DRUMS else 0):
                    self.forward(script, handle, channel, note, False)  # False: the tracks get it too.
        except Exception:
            self.faults.note()

    def _heard(self, status, *data):
        try:
            if status & 0xE0 != 0x80 or status & 0x0F == DRUMS:
                return  # Only 0x80, a key goes up, and 0x90, it goes down
            key = (status & 0x0F) * 128 + data[0]
            (self.down.add if status & 0x10 and data[1] else self.down.discard)(key)
            self._tell()
        except Exception:
            self.faults.note()

    def _tell(self):
        self.say("/stagerig/keys", *sorted(self.down))
        self.again = time.perf_counter() + AGAIN
