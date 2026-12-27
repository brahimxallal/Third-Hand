"""Hears the MIDI keyboards of this PC next to Live, for the small keyboard on Stage.

Windows 11 lets every program hear the same keyboard since its new MIDI service came with version 24H2. Before that, a keyboard belongs
to the program that opened it first, and that has to be Live. So Live always goes first here, and what Windows doesn't share is given
back at once. Then the notes come from Live itself, see stagerig_keys.py.
https://learn.microsoft.com/windows/win32/api/mmeapi/nf-mmeapi-midiinopen
https://microsoft.github.io/MIDI/kb/api-back-compat/
"""

import ctypes
import threading
import time

SHARES = 26100  # The build of Windows 11 24H2, the first one that can share a keyboard
SETTLE = 5      # Seconds that Live has for a keyboard before anybody else touches it
STAYS = 30      # Seconds that the keyboards stay open after the last phone has looked away


class Winmm:
    """The MIDI inputs as Windows gives them. An input is a number that changes when a keyboard comes or goes, so names count."""

    DATA, FUNCTION = 0x3C3, 0x30000  # MIM_DATA, CALLBACK_FUNCTION

    class Caps(ctypes.Structure):
        _fields_ = [("maker", ctypes.c_ushort), ("product", ctypes.c_ushort), ("version", ctypes.c_uint), ("name", ctypes.c_wchar * 32),
                    ("support", ctypes.c_uint)]

    def __init__(self):
        self.dll, self.called = ctypes.WinDLL("winmm"), {}  # What Windows calls has to stay there for as long as it may call it.
        number, handle = ctypes.c_size_t, ctypes.c_void_p
        self.call = ctypes.WINFUNCTYPE(None, handle, ctypes.c_uint, number, number, number)
        self.dll.midiInGetDevCapsW.argtypes = number, ctypes.POINTER(self.Caps), ctypes.c_uint
        self.dll.midiInOpen.argtypes = ctypes.POINTER(handle), ctypes.c_uint, self.call, number, ctypes.c_uint
        for name in ("midiInStart", "midiInReset", "midiInClose"):
            getattr(self.dll, name).argtypes = (handle,)

    def _do(self, name, *args):
        error = getattr(self.dll, name)(*args)
        if error:
            raise OSError(f"{name} {error}")

    def names(self):
        found = []
        for index in range(self.dll.midiInGetNumDevs()):
            about = self.Caps()
            self._do("midiInGetDevCapsW", index, ctypes.byref(about), ctypes.sizeof(about))
            found.append(about.name)
        return found

    def open(self, index, heard):
        """heard gets every short message in a thread of Windows. It must not call anything in here."""
        def told(_, what, __, message, ___):
            if what == self.DATA:
                heard(message & 0xFF, message >> 8 & 0x7F, message >> 16 & 0x7F)
        handle, call = ctypes.c_void_p(), self.call(told)
        self._do("midiInOpen", ctypes.byref(handle), index, call, 0, self.FUNCTION)
        self.called[handle.value] = call
        try:
            self._do("midiInStart", handle)
        except OSError:
            self.close(handle.value)
            raise
        return handle.value

    def close(self, handle):
        try:
            self._do("midiInReset", handle)
            self._do("midiInClose", handle)
        except OSError:
            return  # The keyboard was pulled out. Windows may still know the call.
        self.called.pop(handle, None)


class Keyboards:
    """Opens what the player plays on, and tells a Played what comes from there. All calls into Windows come from one thread."""

    def __init__(self, played, inputs, windows, build, log):
        self.played, self.inputs = played, inputs  # inputs(): the MIDI inputs that tracks hear, as Live calls them, or None without Live
        self.windows, self.shares, self.log = windows, build >= SHARES, log
        self.open, self.refused, self.known, self.failed = {}, set(), None, False
        self.began = self.looked = float("-inf")  # When Live or a keyboard came, and when a phone last showed the keys
        self.lives = False
        self.hears = ""  # "yes", "no": they can't be shared, "none": there is none, or "" as long as nobody has looked
        self.woken = threading.Event()

    @property
    def complete(self):
        """Whether everything is heard here, so that Live has nothing to add."""
        return bool(self.open) and not self.refused

    def run(self):
        while True:
            self.step(time.monotonic())
            self.woken.wait(1)
            self.woken.clear()

    def step(self, now):
        try:
            self._look(now)
            self.failed = False
        except Exception as error:
            if not self.failed:
                self.log("midi-in-failed", error=repr(error))
            self.failed = True
            self._close()

    def _look(self, now):
        wanted = self.inputs()
        if wanted is None:
            self.lives, self.hears = False, ""
            return self._close()
        if not self.lives:
            self.lives, self.began = True, now
        if self.played.eyes:
            self.looked = now
        elif now - self.looked > STAYS:
            return self._close()
        names = self.windows.names()
        found = [(name, names[:index].count(name)) for index, name in enumerate(names)]  # Two keyboards may have the same name.
        if found != self.known:
            if self.known is not None:
                self.began = now
            self.known = found
            self.refused.clear()
            self._close()
        if now - self.began < SETTLE:
            return
        used = [keyboard for keyboard in found if "All Ins" not in wanted and any(_same(keyboard[0], name) for name in wanted)]
        if wanted and not used:
            used = found  # Any of them counts, or Live has another name for it.
        for index, keyboard in enumerate(found):
            if self.shares and keyboard in used and keyboard not in self.open and keyboard not in self.refused:
                self._open(index, keyboard)
        for keyboard in [keyboard for keyboard in self.open if keyboard not in used]:
            self._close(keyboard)
        self.hears = "yes" if self.open else "no" if used else "none"

    def _open(self, index, keyboard):
        """Whoever opens an input of the new service gets a line of their own, also a second time from the same program. A second try
        tells whether this one is shared: github.com/microsoft/MIDI, src/in-box/Client/WinMM/MidiSrvPorts.cpp, CMidiPorts::Open"""
        first = None
        try:
            first = self.windows.open(index, lambda *message: self._heard(keyboard, *message))
            self.windows.close(self.windows.open(index, lambda *_: None))
            self.open[keyboard] = first
        except OSError as error:
            self.refused.add(keyboard)
            if first is not None:
                self.windows.close(first)
            self.log("midi-in-not-shared", error=str(error))

    def _close(self, *keyboards):
        for keyboard in keyboards or list(self.open):
            self.windows.close(self.open.pop(keyboard))
            self.played.gone(keyboard)

    def _heard(self, keyboard, status, one, two):
        what, channel = status & 0xF0, status & 0x0F
        if what in (0x80, 0x90):
            self.played.note(keyboard, channel, one, what == 0x90 and two > 0)
        elif what == 0xB0 and one in (120, 123):  # All sound off, all notes off
            self.played.quiet(keyboard, channel)


def _same(one, other):
    """Windows cuts a name after 31 letters, and Live may know more of it."""
    one, other = one.strip().casefold(), other.strip().casefold()
    return bool(one and other) and (one.startswith(other) or other.startswith(one))
