"""The small keyboard on Stage: names of chords, the key, and how fast it all shows."""

import itertools
import json
import sys
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from played import Played, Tonality, named  # noqa: E402


def keys(text):
    """Midi numbers of notes like "C3 Eb3 G3"."""
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    return {12 * (int(word[-1]) + 1) + names[word[0]] + word.count("#") - word[1:].count("b") for word in text.split()}


# What somebody presses, and what a player calls it. Low notes are first.
CHORDS = {
    # Three notes
    "C3 E3 G3": "C", "E3 G3 C4": "C/E", "G2 E3 C4": "C/G", "A2 C3 E3": "Am", "C3 Eb3 G3": "Cm", "Eb3 G3 C4": "Cm/Eb",
    "B2 D3 F3": "Bdim", "C3 E3 G#3": "Caug", "C3 D3 G3": "Csus2", "G2 C3 D3": "Gsus4", "D3 G3 A3": "Dsus4", "F#2 A2 C#3": "F#m", "Bb2 D3 F3": "Bb",
    # Four
    "C3 E3 G3 Bb3": "C7", "C3 E3 G3 B3": "Cmaj7", "A2 C3 E3 G3": "Am7", "C3 Eb3 G3 Bb3": "Cm7", "B2 D3 F3 A3": "Bm7b5", "B2 D3 F3 Ab3": "Bdim7",
    "C3 E3 G3 A3": "C6", "C3 Eb3 G3 A3": "Cm6", "C3 Eb3 G3 B3": "CmMaj7", "G2 C3 D3 F3": "G7sus4", "C3 E3 G3 D4": "Cadd9", "C3 Eb3 G3 D4": "Cmadd9",
    "G2 A2 C3 E3": "Am7/G", "Bb2 C3 E3 G3": "C7/Bb", "E3 G3 B3 C4": "Cmaj7/E", "C3 E3 G#3 Bb3": "C7#5", "C3 E3 G#3 B3": "Cmaj7#5",
    # Without the fifth, as in small hands
    "C3 E3 Bb3": "C7", "C3 E3 B3": "Cmaj7", "C3 Eb3 Bb3": "Cm7", "D2 C3 F3": "Dm7", "C3 E3 Bb3 D4": "C9", "C3 Eb3 Bb3 D4": "Cm9", "C3 E3 B3 D4": "Cmaj9",
    # Five and more
    "C3 E3 G3 Bb3 D4": "C9", "C3 E3 G3 B3 D4": "Cmaj9", "D2 F3 A3 C4 E4": "Dm9", "C3 E3 G3 A3 D4": "C6/9", "C3 Eb3 G3 Bb3 F4": "Cm11",
    "C3 Eb3 G3 Bb3 D4 F4": "Cm11", "C3 E3 Bb3 A4": "C13", "C3 E3 G3 Bb3 D4 A4": "C13", "C3 E3 G3 B3 D4 A4": "Cmaj13",
    "G2 B2 F3 Ab3": "G7b9", "G2 B2 D3 F3 Ab3": "G7b9", "E2 G#2 D3 G3": "E7#9", "C3 E3 G3 B3 F#4": "Cmaj7#11", "C3 E3 G3 Bb3 F#4": "C7#11",
    # Another chord over a bass
    "G2 F3 A3 C4": "F/G", "D2 C3 E3 G3": "C/D", "C2 G3 B3 D4": "G/C", "G2 D3 F3 A3 C4": "Dm7/G", "D2 A2 C3 E3 G3": "Am7/D", "C2 Bb2 D3 F3": "Bb/C",
    # Two hands, and the same note in more octaves
    "C2 G2 E3 G3 C4 E4": "C", "A1 A2 C4 E4 A4": "Am", "E2 C3 G3 C4 E4": "C/E", "C3 G3": "C5", "G2 G3 D4": "G5",
}
# What has no name shows its notes, from the lowest to the highest.
NOTES = {"C3": "C", "F#3": "F#", "Bb2 Bb3": "Bb", "C3 E3": "C E", "E3 C4": "E C", "C3 F3": "C F", "C3 Db3 D3": "C Db D", "C3 C#3 D3 Eb3 E3 F3 F#3": "C Db D Eb E"}


class ChordNames(unittest.TestCase):
    def test_every_chord_has_the_name_a_player_calls_it(self):
        wrong = {pressed: (named(keys(pressed)), name) for pressed, name in CHORDS.items() if named(keys(pressed)) != (name, "chord")}
        self.assertEqual({}, wrong)

    def test_what_has_no_name_shows_its_notes(self):
        wrong = {pressed: named(keys(pressed)) for pressed, name in NOTES.items()
                 if named(keys(pressed)) != (name, "note" if " " not in name else "notes")}
        self.assertEqual({}, wrong)
        self.assertEqual(("", ""), named(()))

    def test_a_chord_keeps_its_name_in_every_key_and_octave(self):
        plain = dict(zip("C C# D Eb E F F# G Ab A Bb B".split(), range(12)), **{"Db": 1, "D#": 3, "Gb": 6, "G#": 8, "A#": 10, "Cb": 11, "Fb": 4, "E#": 5, "B#": 0})

        def shape(name):  # Its root counted from C, what it is, and its bass
            low = name.partition("/")[2] if not name.endswith("6/9") else ""
            size = 2 if name[1:2] in ("b", "#") else 1
            return plain[name[:size]], name[size:].removesuffix("/" + low) if low else name[size:], plain.get(low)
        for (pressed, name), up in itertools.product(CHORDS.items(), range(-12, 12)):
            root, kind, low = shape(name)
            got = shape(named({note + up for note in keys(pressed)})[0])
            self.assertEqual(((root + up) % 12, kind, None if low is None else (low + up) % 12), got, (pressed, up))

    def test_signs_follow_the_key(self):
        for pressed, key, name in (
                ("Eb3 G3 Bb3", (3, "major"), "Eb"), ("Eb3 G3 Bb3", (4, "major"), "D#"), ("Ab2 C3 Eb3", (5, "minor"), "Ab"), ("Ab2 C3 Eb3", (4, "major"), "G#"),
                ("F#3 A#3 C#4", (11, "major"), "F#"), ("F#3 A#3 C#4", (1, "major"), "Gb"), ("G#2 B2 E3", (9, "minor"), "E/G#"), ("Eb3", (4, "major"), "D#"),
                ("Eb3", (10, "major"), "Eb"), ("C3 Eb3", (0, "minor"), "C Eb")):
            self.assertEqual(name, named(keys(pressed), key)[0], (pressed, key))


def play(tonality, *chords, seconds=1.0, now=0.0):
    for chord in chords:
        tonality.hears(keys(chord), now)
        tonality.hears(set(), now + seconds * .9)
        now += seconds
    return now


class KeyOfThePlayer(unittest.TestCase):
    """Third Hand says in which key somebody plays, and says nothing as long as it isn't clear."""

    C, G, AM, F, DM, E7 = "C3 E3 G3", "G2 B2 D3", "A2 C3 E3", "F2 A2 C3", "D3 F3 A3", "E2 G#2 B2 D3"

    def test_usual_chords_give_their_key(self):
        for name, key, chords in (
                ("C F G C", (0, "major"), (self.C, self.F, self.G, self.C)), ("Dm G C C", (0, "major"), (self.DM, self.G, self.C, self.C)),
                ("Am Dm E7 Am", (9, "minor"), (self.AM, self.DM, self.E7, self.AM)),
                ("Eb Ab Bb Eb", (3, "major"), ("Eb3 G3 Bb3", "Ab2 C3 Eb3", "Bb2 D3 F3", "Eb3 G3 Bb3")),
                ("Cm Fm G7 Cm", (0, "minor"), ("C3 Eb3 G3", "F2 Ab2 C3", "G2 B2 D3 F3", "C3 Eb3 G3"))):
            tonality = Tonality()
            now = play(tonality, *chords * 3)
            self.assertEqual(key, tonality.key(now), name)

    def test_a_scale_gives_its_key(self):
        tonality = Tonality()
        now = play(tonality, *"D3 E3 F#3 G3 A3 B3 C#4 D4 C#4 B3 A3 G3 F#3 E3 D3".split(), seconds=.4)
        self.assertEqual((2, "major"), tonality.key(now))

    def test_nothing_is_said_too_early_or_when_it_is_not_clear(self):
        tonality = Tonality()
        self.assertIsNone(tonality.key(0))
        self.assertIsNone(tonality.key(play(tonality, self.C)), "One chord is no key.")
        chromatic = Tonality()
        self.assertIsNone(chromatic.key(play(chromatic, *(f"{note}{octave}" for octave in "345" for note in "C C# D D# E F F# G G# A A# B".split()), seconds=.2)))

    def test_it_follows_to_another_key_and_does_not_waver(self):
        tonality, said = Tonality(), []
        now = play(tonality, *(self.C, self.F, self.G, self.C) * 4)
        self.assertEqual((0, "major"), tonality.key(now))
        for _ in range(8):
            for chord in ("E3 G#3 B3", "A2 C#3 E3", "B2 D#3 F#3", "E3 G#3 B3"):
                now = play(tonality, chord, now=now)
                said.append(tonality.key(now))
        self.assertEqual((4, "major"), said[-1])
        self.assertLessEqual(sum(a != b for a, b in zip(said, said[1:])), 2, said)
        # One strange chord doesn't change it, and a pause doesn't either.
        now = play(tonality, "Bb2 D3 F3", now=now)
        self.assertEqual((4, "major"), tonality.key(now))
        self.assertEqual((4, "major"), tonality.key(now + 60))
        # After a long break somebody plays something else.
        self.assertIsNone(tonality.key(now + 3600))


class Pressed(unittest.TestCase):
    """What the phones get to see."""

    def setUp(self):
        self.now = 100.0
        self.played = Played(clock=lambda: self.now)

    def press(self, text, on=True, source="keyboard", channel=0):
        for note in sorted(keys(text)):
            self.played.note(source, channel, note, on)

    def seen(self, after=0.0):
        self.now += after
        picture = self.played.look()
        return picture["on"], picture["chord"], picture["kind"], picture["held"]

    def test_keys_light_at_once_and_the_name_waits_until_the_hand_is_down(self):
        self.assertEqual(([], "", "", False), self.seen())
        self.press("C3")
        self.assertEqual(([0], "", "", True), self.seen())
        self.press("E3 G3")
        self.assertEqual(([0, 4, 7], "", "", True), self.seen(.01), "It names a chord before the hand is down.")
        self.assertEqual(([0, 4, 7], "C", "chord", True), self.seen(.06))

    def test_the_last_chord_stays_after_letting_go(self):
        self.press("C3 E3 G3")
        self.seen(.1)
        self.press("G3", False)
        self.assertEqual(([0, 4], "C", "chord", True), self.seen(.02), "A finger that goes up a little earlier changes the name.")
        self.press("C3 E3", False)
        self.assertEqual(([], "C", "chord", False), self.seen(.02))
        self.assertEqual(([], "C", "chord", False), self.seen(30))

    def test_a_very_short_chord_has_a_name_too(self):
        self.press("A2 C3 E3")
        self.now += .02
        self.press("A2 C3 E3", False)
        self.assertEqual(([], "Am", "chord", False), self.seen())

    def test_what_is_still_held_gets_its_own_name_in_a_moment(self):
        self.press("C3 E3 G3 Bb3")
        self.seen(.1)
        self.press("Bb3", False)
        self.assertEqual("C7", self.seen(.05)[1])
        self.assertEqual("C", self.seen(.3)[1])

    def test_from_one_chord_to_the_next_nothing_else_is_named(self):
        """Fingers of the last chord are still down when the next one begins, for a longer or shorter time."""
        for over in (0, .02, .06, .12):
            self.played.clear()
            self.press("C3 E3 G3")
            said = [self.seen(.4)[1]]
            self.press("F3 A3 C4")
            for step in range(12):
                if step == round(over / .02):
                    self.press("C3 E3 G3", False)
                said.append(self.seen(.02)[1])
            self.assertEqual(["C", "F"], [name for name, _ in itertools.groupby(said)], over)

    def test_a_melody_shows_one_note_after_the_other(self):
        self.press("C4")
        said = [self.seen(.3)[1]]
        for last, note in (("C4", "D4"), ("D4", "E4")):
            self.press(note)
            self.now += .03
            self.press(last, False)
            said += [self.seen(.05)[1] for _ in range(6)]
        self.assertEqual(["C", "D", "E"], [name for name, _ in itertools.groupby(said)])

    def test_a_chord_that_rolls_up_slowly_is_named_once(self):
        said = []
        for note in ("C3", "E3", "G3", "Bb3"):
            self.press(note)
            said += [self.seen(.02)[1] for _ in range(5 if note != "G3" else 2)]
        said.append(self.seen(.2)[1])
        self.assertEqual(["", "C7"], [name for name, _ in itertools.groupby(said)])

    def test_two_keyboards_are_one_chord_and_drums_are_none(self):
        self.press("D2", source="lower")
        self.press("C3 E3 G3", source="upper", channel=3)
        self.press("C1 F#1", channel=9)
        self.assertEqual(([0, 2, 4, 7], "C/D", "chord", True), self.seen(.1))

    def test_the_same_note_heard_twice_goes_when_the_last_one_does(self):
        for source in ("keyboard", "live"):
            self.press("C3 E3 G3", source=source)
        self.press("C3 E3 G3", False)
        self.assertEqual([0, 4, 7], self.seen()[0])
        self.played.hold("live", ())
        self.assertEqual([], self.seen()[0])

    def test_live_says_all_held_notes_each_time(self):
        self.played.hold("live", [(0, 60), (0, 64), (0, 67), (9, 36)])
        self.assertEqual(([0, 4, 7], "C", "chord", True), self.seen(.1))
        self.played.hold("live", [(0, 62), (0, 65), (0, 69)])
        self.assertEqual(([2, 5, 9], "Dm", "chord", True), self.seen(.1))

    def test_a_keyboard_that_goes_away_lets_go_of_its_notes(self):
        self.press("C3 E3 G3")
        self.press("B3", source="other")
        self.played.gone("keyboard")
        self.assertEqual([11], self.seen()[0])
        self.played.clear()
        self.assertEqual([], self.seen()[0])

    def test_the_key_of_the_song_comes_first(self):
        for _ in range(3):
            for chord in ("C3 E3 G3", "F2 A2 C3", "G2 B2 D3", "C3 E3 G3"):
                self.press(chord)
                self.now += .9
                self.press(chord, False)
                self.now += .1
        self.assertEqual("C", self.played.look()["key"])
        self.played.in_key((3, "major"))
        self.assertEqual("Eb", self.played.look()["key"])
        self.played.in_key((9, "minor"))
        self.assertEqual("Am", self.played.look()["key"])
        self.played.in_key(None)
        self.assertEqual("C", self.played.look()["key"])
        self.played.in_key(None, 2)
        self.assertEqual("D", self.played.look()["key"])
        self.played.in_key(None, -1)
        self.assertEqual("B", self.played.look()["key"])

    def test_transpose_changes_a_held_inversion_without_losing_its_note_offs(self):
        self.press("E3 G3 C4")
        self.assertEqual("C/E", self.seen(.1)[1])
        self.played.in_key(None, -5)
        self.assertEqual(([2, 7, 11], "G/B"), self.seen()[:2])
        self.press("E3 G3 C4", False)
        self.assertEqual([], self.seen()[0])
        self.assertEqual("G/B", self.seen()[1])

    def test_a_chord_is_written_anew_when_the_key_changes(self):
        self.press("Eb3 G3 Bb3")
        self.assertEqual("Eb", self.seen(.1)[1])
        self.played.in_key((4, "major"))
        self.assertEqual("D#", self.seen()[1])


class Line(unittest.TestCase):
    """The line to one phone: only the newest, at once, and nothing twice."""

    def listen(self, quiet):
        self.played, self.stays, self.got = Played(), True, []

        def run():
            for event in self.played.events(lambda: self.stays, quiet=quiet):
                self.got.append(event)
        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop)
        self.until(self.shown)
        self.assertEqual([], self.shown()[0]["on"])

    def stop(self):
        self.stays = False
        with self.played.news:
            self.played.news.notify_all()
        self.thread.join(5)
        self.assertFalse(self.thread.is_alive())

    def shown(self):
        return [json.loads(event.split("data: ", 1)[1]) for event in list(self.got) if event.startswith("event: keys")]

    def until(self, what, seconds=5):
        end = time.monotonic() + seconds
        while not what() and time.monotonic() < end:
            time.sleep(.002)
        self.assertTrue(what(), self.shown()[-3:])

    def test_a_chord_reaches_the_phone_at_once(self):
        self.listen(quiet=60)  # No ping brings anything here, so each picture comes by itself.
        keys, names = [], []
        for name, notes in [("C", (60, 64, 67)), ("F", (65, 69, 72))] * 4:
            pressed = time.monotonic()
            for note in notes:
                self.played.note("keyboard", 0, note, True)
            self.until(lambda: self.shown()[-1]["on"] == sorted(note % 12 for note in notes))
            keys.append(time.monotonic() - pressed)
            self.until(lambda: self.shown()[-1]["chord"] == name)
            names.append(time.monotonic() - pressed)
            self.played.hold("keyboard", ())
            self.until(lambda: not self.shown()[-1]["held"])
        # A busy machine only ever adds time. So the quickest one says how quick this is.
        self.assertLess(min(keys), .04, f"The keys come too late: {keys}")
        self.assertLess(min(names), .15, f"The name comes too late: {names}")
        self.assertFalse([event for event in self.got if event.startswith("event: ping")], "The line never rests.")

    def test_silence_is_no_dead_line_and_nothing_comes_twice(self):
        self.listen(quiet=.05)
        self.played.hold("keyboard", {(0, 60), (0, 64), (0, 67)})
        self.until(lambda: self.shown()[-1]["chord"] == "C")
        before = len(self.got)
        self.until(lambda: self.got[before:].count("event: ping\ndata: 1\n\n") > 2)
        shown = self.shown()
        self.assertTrue(all(a != b for a, b in zip(shown, shown[1:])), "The same picture came twice.")


if __name__ == "__main__":
    unittest.main()
