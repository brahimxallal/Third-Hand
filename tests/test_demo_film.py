"""The film of the demo: what its camera would have seen while somebody played."""

import struct
import unittest
from pathlib import Path
from types import SimpleNamespace as Obj
from unittest.mock import patch

import demo_take

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = {"18538067", "1549a966", "1654ae6b", "ae", "e0", "1f43b675"}  # What has more parts inside


def parts(data):
    """What stands in a WebM file, one after the other: the name of each part and what is in it."""
    at = 0
    while at < len(data):
        long = 9 - data[at].bit_length()
        name, at = data[at:at + long].hex(), at + long
        wide = 9 - data[at].bit_length()
        size, at = int.from_bytes(data[at:at + wide], "big") & (1 << 7 * wide) - 1, at + wide
        if name in FOLDERS:
            yield from parts(data[at:at + size])
        else:
            yield name, data[at:at + size]
        at += size


def read(data):
    """A film: how long, how wide and how high it says it is, and each picture with its time in seconds."""
    film, now = Obj(pictures=[]), 0
    for name, what in parts(data):
        if name == "4489":
            film.seconds = struct.unpack(">d", what)[0] / 1000
        elif name in ("b0", "ba"):
            setattr(film, {"b0": "wide", "ba": "high"}[name], int.from_bytes(what, "big"))
        elif name == "e7":
            now = int.from_bytes(what, "big") / 1000
        elif name == "a3":
            film.pictures.append((now, what[4:]))
    return film


class DemoFilmTests(unittest.TestCase):
    def played(self, began, seconds, tempo):
        """What the small keyboard shows while the demo plays: the time since the film began, and the keys."""
        now, seen = [began], []

        def sleep(pause):
            now[0] += pause
            played.eyes = now[0] < began + seconds
        played = Obj(eyes=True, song=None, hold=lambda who, keys: seen.append((now[0] - began, {key for _, key in keys})), gone=lambda who: None)
        with patch("demo_take.threading.Thread", lambda target, **more: Obj(start=target)), \
                patch("demo_take.time", Obj(monotonic=lambda: now[0], sleep=sleep)):
            demo_take.DemoLive(Obj(played=played, tempo=tempo, is_playing=True)).play_keys()
        return seen

    def test_the_hands_play_what_the_small_keyboard_shows(self):
        chords = [{48 + step for step in chord} for chord in demo_take.DemoLive.TURN["major"]]
        pictures = demo_take.pictures()
        self.assertEqual(len(set(pictures)), 8)
        for began, seconds, tempo in ((1000.0, 20, 108), (1003.3, 9.5, 71.5), (0.0, 12, 120)):
            film = read(demo_take.film(seconds, began, tempo))
            for at, keys in self.played(began, seconds, tempo):
                shown = pictures.index([picture for time, picture in film.pictures if time <= at + .002][-1])
                edge = min(abs(at - time) for time, _ in film.pictures[1:])
                if edge > .002:
                    self.assertEqual(shown % 2 == 0 and chords[shown // 2], keys or False, (tempo, at))

    def test_the_hands_are_on_their_way_to_the_next_chord(self):
        pictures = demo_take.pictures()
        order = [pictures.index(picture) for _, picture in read(demo_take.film(10, 0, 120)).pictures]
        self.assertEqual(order[:10], [0, 3, 2, 5, 4, 7, 6, 1, 0, 3])

    def test_a_browser_finds_every_place_at_once(self):
        film = read(demo_take.film(7.25, 3, 108))
        self.assertEqual((film.seconds, film.pictures[0][0]), (7.25, 0))
        self.assertLessEqual(film.pictures[-1][0], 7.25)
        self.assertEqual([time for time, _ in film.pictures], sorted({time for time, _ in film.pictures}))
        for _, picture in film.pictures:
            self.assertEqual((picture[0] & 1, picture[3:6]), (0, b"\x9d\x01\x2a"))  # It needs no other picture before it.
            self.assertEqual(struct.unpack("<HH", picture[6:10]), (film.wide, film.high))

    def test_a_picture_that_would_begin_in_the_last_instant_is_left_out(self):
        times = [time for time, _ in read(demo_take.film(2.0558, 0, 108)).pictures]  # The next one would come at 2.0556 s.
        self.assertEqual(times, sorted(times))

    def test_it_is_upright_and_sharp_like_the_film_of_a_phone(self):
        film = read(demo_take.film(1))
        self.assertEqual((film.wide, film.high), (720, 1280))

    def test_the_build_packs_its_pictures(self):
        build = (ROOT / "scripts/build-exe.ps1").read_text(encoding="utf-8")
        self.assertTrue(r'"$root\demo\*.webp;demo"' in build, "The build leaves the pictures of the demo's film out.")


if __name__ == "__main__":
    unittest.main()
