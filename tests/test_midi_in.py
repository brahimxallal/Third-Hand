"""The keyboards that Third Hand hears next to Live. Windows is a stand-in here, except in the last test."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import midi_in  # noqa: E402
from midi_in import SETTLE, STAYS, Keyboards  # noqa: E402
from played import Played  # noqa: E402

ON, OFF, CONTROL = 0x90, 0x80, 0xB0


class Windows:
    """The MIDI inputs of a PC and the programs that have them open. shared: whether more than one may."""

    def __init__(self, *names, shared=True):
        self.list, self.shared, self.users, self.number, self.tries, self.broken = list(names), shared, [], 0, [], False

    def names(self):
        if self.broken:
            raise OSError("midiInGetDevCaps 1")
        return list(self.list)

    def open(self, index, heard, who="Third Hand"):
        name = self.list[index]
        self.tries.append(name)
        if not self.shared and any(name == used for used, *_ in self.users):
            raise OSError("midiInOpen 4")
        self.number += 1
        self.users.append((name, self.number, heard, who))
        return self.number

    def close(self, handle):
        assert any(user[1] == handle for user in self.users), "Closed twice"
        self.users = [user for user in self.users if user[1] != handle]

    def ours(self):
        return sorted(name for name, _, _, who in self.users if who == "Third Hand")

    def live(self, *names):
        for name in names:
            self.open(self.list.index(name), lambda *_: None, "Live")

    def play(self, name, status, one, two=100):
        for used, _, heard, _ in list(self.users):
            if used == name:
                heard(status, one, two)


class NextToLive(unittest.TestCase):
    def setUp(self):
        self.now, self.connected, self.inputs, self.logged = 1000.0, True, {"Upper Keys", "Lower Keys"}, []
        self.windows = Windows("Upper Keys", "Lower Keys", "Pads")

    def begin(self, build=26200, watched=True, live=("Upper Keys", "Lower Keys")):
        self.windows.live(*live)
        self.windows.tries = []
        self.played = Played(clock=lambda: self.now)
        self.played.eyes = int(watched)
        self.keyboards = Keyboards(self.played, lambda: self.inputs if self.connected else None, self.windows, build,
                                   lambda what, **more: self.logged.append((what, more)))

    def go(self, seconds=SETTLE + 1):
        for _ in range(round(seconds)):
            self.now += 1
            self.keyboards.step(self.now)

    def on(self):
        return self.played.look()["on"]

    def test_it_hears_the_keyboards_that_the_tracks_use(self):
        self.begin()
        self.go()
        self.assertEqual(["Lower Keys", "Upper Keys"], self.windows.ours())
        self.windows.play("Upper Keys", ON, 60)
        self.windows.play("Upper Keys", ON + 3, 64)
        self.windows.play("Lower Keys", ON, 43)
        self.assertEqual([0, 4, 7], self.on())
        self.windows.play("Upper Keys", OFF, 60)
        self.windows.play("Upper Keys", ON + 3, 64, 0)  # A keyboard may say it this way too.
        self.assertEqual([7], self.on())
        self.assertEqual("yes", self.keyboards.hears)

    def test_other_messages_are_no_notes_and_all_notes_off_is_heard(self):
        self.begin()
        self.go()
        for status, one, two in ((CONTROL, 64, 127), (CONTROL, 1, 60), (0xE0, 0, 64), (0xD0, 60, 0), (0xF8, 0, 0), (0xA0, 60, 90)):
            self.windows.play("Upper Keys", status, one, two)
        self.assertEqual([], self.on())
        for silence in (120, 123):
            self.windows.play("Upper Keys", ON, 60)
            self.windows.play("Upper Keys", ON + 1, 62)
            self.windows.play("Upper Keys", CONTROL, silence, 0)
            self.assertEqual([2], self.on(), "It ends the notes of one channel.")
            self.windows.play("Upper Keys", OFF + 1, 62)

    def test_names_are_compared_the_way_windows_cuts_them(self):
        self.windows = Windows("Launchkey Mini MK3 (LKMK3 MIDI ", "MIDIIN2 (Launchkey Mini MK3 (LK")
        self.inputs = {"Launchkey Mini MK3 (LKMK3 MIDI IN)"}
        self.begin(live=("Launchkey Mini MK3 (LKMK3 MIDI ",))
        self.go()
        self.assertEqual(["Launchkey Mini MK3 (LKMK3 MIDI "], self.windows.ours())

    def test_all_ins_means_every_keyboard(self):
        self.inputs = {"All Ins", "Upper Keys"}
        self.begin()
        self.go()
        self.assertEqual(["Lower Keys", "Pads", "Upper Keys"], self.windows.ours())
        self.assertTrue(self.keyboards.complete)

    def test_what_no_track_can_hear_stays_closed(self):
        self.inputs = set()
        self.begin(live=())
        self.go()
        self.assertEqual(([], "none"), (self.windows.tries, self.keyboards.hears))

    def test_nothing_is_open_without_live_or_when_nobody_looks(self):
        self.connected = False
        self.begin(live=())
        self.go(30)
        self.assertEqual([], self.windows.tries)
        self.connected, self.played.eyes = True, 0
        self.go(30)
        self.assertEqual([], self.windows.tries)
        self.played.eyes = 1
        self.go(1)
        self.assertEqual(["Lower Keys", "Upper Keys"], self.windows.ours(), "Live has been there for long, so it comes at once.")
        self.played.eyes = 0
        self.go(STAYS - 1)
        self.assertEqual(2, len(self.windows.ours()), "It lets go although somebody only looked at another page.")
        self.go(3)
        self.assertEqual([], self.windows.ours())
        self.played.eyes = 1
        self.go(1)
        self.assertEqual(2, len(self.windows.ours()))
        self.connected = False
        self.go(1)
        self.assertEqual([], self.windows.ours(), "Live is gone, and will want them first when it comes back.")
        self.assertEqual("", self.keyboards.hears, "The phone would say Play a chord, and nobody would hear it.")

    def test_live_comes_first(self):
        """A program that starts opens its keyboards within some seconds."""
        self.connected = False
        self.begin(live=())
        self.go(3)
        self.connected = True
        self.go(SETTLE - 1)
        self.assertEqual([], self.windows.tries)
        self.go(3)
        self.assertEqual(["Lower Keys", "Upper Keys"], self.windows.ours())

    def test_a_keyboard_that_is_plugged_in_goes_to_live_first(self):
        self.begin()
        self.go()
        self.windows.play("Upper Keys", ON, 60)
        self.windows.list.append("New Keys")
        self.inputs = {"Upper Keys", "New Keys"}
        self.windows.tries = []
        self.go(SETTLE - 1)
        self.assertEqual([], self.windows.tries)
        self.assertEqual([], self.on(), "A note of before hangs.")
        self.go(3)
        self.assertEqual(["New Keys", "Upper Keys"], self.windows.ours())

    def test_a_keyboard_that_is_pulled_out_lets_go_of_its_notes(self):
        self.begin()
        self.go()
        self.windows.play("Upper Keys", ON, 60)
        self.windows.list.remove("Upper Keys")
        self.go(1)
        self.assertEqual([], self.on())
        self.go()
        self.assertEqual(["Lower Keys"], self.windows.ours())

    def test_it_never_takes_a_keyboard_away_from_live(self):
        """Without the new MIDI of Windows a keyboard belongs to one program."""
        self.windows.shared = False
        self.begin(live=("Upper Keys",))  # The set of the player knows the other one too, but Live hasn't opened it.
        self.go(60)
        self.assertEqual([], self.windows.ours())
        self.assertEqual((1, 2), (self.windows.tries.count("Upper Keys"), self.windows.tries.count("Lower Keys")), "It knocks again and again.")
        self.assertEqual(("no", False), (self.keyboards.hears, self.keyboards.complete))

    def test_what_nobody_shares_is_given_back_at_once(self):
        self.windows.shared, self.inputs = False, {"All Ins"}
        self.begin(live=())
        self.go(60)
        self.assertEqual([], self.windows.ours(), "Live can't have its keyboard any more.")
        self.assertEqual([2] * 3, [self.windows.tries.count(name) for name in self.windows.list])
        self.windows.live("Upper Keys")
        self.assertEqual("no", self.keyboards.hears)

    def test_an_older_windows_is_left_alone(self):
        self.begin(build=22631)
        self.go(60)
        self.assertEqual(([], "no"), (self.windows.tries, self.keyboards.hears))
        self.windows.list = []
        self.go()
        self.assertEqual("none", self.keyboards.hears)

    def test_a_pc_without_a_keyboard_says_so(self):
        self.windows = Windows()
        self.begin(live=())
        self.assertEqual("", self.keyboards.hears)
        self.go()
        self.assertEqual("none", self.keyboards.hears)

    def test_trouble_with_windows_ends_nothing(self):
        self.begin()
        self.windows.broken = True
        self.go(30)
        self.assertEqual(1, len([what for what, _ in self.logged if what == "midi-in-failed"]), "It fills the log.")
        self.windows.broken = False
        self.go()
        self.assertEqual(2, len(self.windows.ours()))


@unittest.skipUnless(os.name == "nt", "Only Windows has these inputs.")
class RealWindows(unittest.TestCase):
    def test_windows_answers(self):
        windows = midi_in.Winmm()
        names = windows.names()
        self.assertIsInstance(names, list)
        with self.assertRaises(OSError):
            windows.open(len(names) + 50, lambda *_: None)
        for index in range(len(names)):
            windows.close(windows.open(index, lambda *_: None))


if __name__ == "__main__":
    unittest.main()
