"""What somebody plays right now, for the small keyboard on Stage: the keys that are down, the chord and the key."""

import contextlib
import json
import re
import threading
import time

from chords import key_name, label, names

DRUMS = 9     # Channel 10, as players count. There a note is a drum and no pitch.
DOWN = 0.05   # Seconds after the last key until a chord gets its name. A hand doesn't land all at once.
SLOW = 0.15   # The same for what has no name as a chord. Mostly the rest of the hand comes, or the last chord is still held.
UP = 0.2      # Seconds until what is still held gets its name. Fingers go up one after the other, and that is no new chord.

# Half tones above the root: what has to be there, what may be there as well, and how unusual the name is.
SHAPES = (
    ("", (0, 4, 7), (), 0), ("m", (0, 3, 7), (), 0), ("dim", (0, 3, 6), (), 1), ("aug", (0, 4, 8), (), 1), ("sus4", (0, 5, 7), (), 1),
    ("sus2", (0, 2, 7), (), 2),
    ("7", (0, 4, 10), (7,), 1), ("maj7", (0, 4, 11), (7,), 1), ("m7", (0, 3, 10), (7,), 1), ("m7b5", (0, 3, 6, 10), (), 1), ("dim7", (0, 3, 6, 9), (), 1),
    ("mMaj7", (0, 3, 11), (7,), 2), ("6", (0, 4, 7, 9), (), 2), ("m6", (0, 3, 7, 9), (), 2), ("7sus4", (0, 5, 7, 10), (), 2),
    ("add9", (0, 2, 4, 7), (), 2), ("madd9", (0, 2, 3, 7), (), 2), ("9", (0, 2, 4, 10), (7,), 2), ("maj9", (0, 2, 4, 11), (7,), 2),
    ("m9", (0, 2, 3, 10), (7,), 2), ("6/9", (0, 2, 4, 7, 9), (), 2), ("m6/9", (0, 2, 3, 7, 9), (), 2),
    ("m11", (0, 3, 5, 10), (2, 7), 3), ("13", (0, 4, 9, 10), (2, 7), 3), ("maj13", (0, 4, 9, 11), (2, 7), 3), ("7b9", (0, 1, 4, 10), (7,), 3),
    ("7#9", (0, 3, 4, 10), (7,), 3), ("7b5", (0, 4, 6, 10), (), 3), ("7#11", (0, 4, 6, 7, 10), (2,), 3), ("7#5", (0, 4, 8, 10), (), 3),
    ("maj7#11", (0, 4, 6, 11), (2, 7), 3), ("maj7#5", (0, 4, 8, 11), (), 3),
)
TURNED = 3  # How much less usual a chord is with its third, fifth or seventh in the bass
OVER = 5    # and over a bass that isn't in it. Only the simple ones are named that way.
SIMPLE = ("", "m", "dim", "7", "maj7", "m7", "m7b5")


def _guess(pitches, bass):
    """(root, shape) for these pitches with this one in the bass, or None if nobody has a name for it."""
    found = []
    for root in pitches:
        above = {(pitch - root) % 12 for pitch in pitches}
        for shape, needed, also, unusual in SHAPES:
            if above.issuperset(needed) and above.issubset(needed + also):
                low = (bass - root) % 12
                if low in (0, 3, 4, 6, 7, 8, 10, 11):
                    found.append((unusual + (TURNED if low else 0) + (also[-1:] == (7,) and 7 not in above) / 2, root, shape))
            elif root != bass and shape in SIMPLE and above - {(bass - root) % 12} == set(needed + also):
                found.append((unusual + OVER, root, shape))
    return min(found)[1:] if found else None


def named(notes, key=None):
    """What a player calls these keys, and what it is: a "chord", one "note", or "notes" that are no chord. key: (tonic, mode)."""
    pitches = list(dict.fromkeys(note % 12 for note in sorted(notes)))
    if not pitches:
        return "", ""
    bass = pitches[0]
    if len(pitches) == 2 and (pitches[1] - bass) % 12 == 7:
        return names(*key or (bass, "major"))[bass] + "5", "chord"
    chord = _guess(pitches, bass) if len(pitches) > 2 else None
    if not chord:
        return " ".join(names(*key or (0, "major"))[pitch] for pitch in pitches[:5]), "note" if len(pitches) == 1 else "notes"
    root, shape = chord
    minor, dim = shape[:1] == "m" and shape[:3] != "maj" or shape[:3] == "dim", shape[:3] == "dim" or shape == "m7b5"
    whole = label(root, bass, "dim" if dim else "aug" if shape == "aug" else "maj", *key or (root, "minor" if minor else "major"))
    first, low = re.match("[A-G][b#]?", whole)[0], whole.partition("/")[2]
    return first + shape + ("/" + low if low else ""), "chord"


# How much a note belongs to a key, from its first note on: how long it sounds in the music of that key.
# Albrecht and Shanahan 2013, The Use of Large Corpora to Train a New Type of Key-Finding Algorithm, Music Perception 31
BELONGS = {"major": (.238, .006, .111, .006, .137, .094, .016, .214, .009, .080, .008, .081),
           "minor": (.220, .006, .104, .123, .019, .103, .012, .214, .062, .022, .061, .052)}


class Tonality:
    """In which key somebody plays, by how long every note has sounded lately. Older ones count less, so it follows to another key."""

    HALF = 12.0    # Seconds of playing after which a note counts half
    LONG = 2.0     # A note that is held longer counts no more than this.
    ENOUGH = 4.0   # Seconds of playing before anything is said
    BREAK = 300.0  # Seconds without a note after which it is something else
    FITS = .6      # The least that a key has to fit, from 0 to 1. With all twelve notes none reaches it.
    CLEAR = .05    # How much better it has to fit than the next one

    def __init__(self):
        self.sounded, self.time = [0.0] * 12, 0.0
        self.held, self.since = (), 0.0
        self.said = None

    def _until(self, now):
        """How long every note has sounded until now, and for how long anything has."""
        lasted = min(max(0.0, now - self.since), self.LONG) if self.held else 0.0
        fades = .5 ** (lasted / self.HALF)
        return [past * fades + (lasted if pitch in self.held else 0) for pitch, past in enumerate(self.sounded)], self.time * fades + lasted

    def hears(self, notes, now):
        if now - self.since > self.BREAK:
            self.__init__()
        self.sounded, self.time = self._until(now)
        self.held, self.since = {note % 12 for note in notes}, now

    def key(self, now):
        """(tonic, mode), or None as long as it isn't clear."""
        if now - self.since > self.BREAK:
            return None
        sounded, seconds = self._until(now)
        if seconds < self.ENOUGH or sum(past > 0 for past in sounded) < 5:
            return self.said
        fits = {(tonic, mode): _alike(sounded, tonic, mode) for mode in BELONGS for tonic in range(12)}
        best, second = sorted(fits, key=fits.get, reverse=True)[:2]
        if fits[best] > self.FITS and fits[best] - fits[self.said or second] > self.CLEAR:
            self.said = best
        return self.said


def _alike(sounded, tonic, mode):
    """The correlation between what has sounded and a key."""
    middle, belongs = sum(sounded) / 12, BELONGS[mode]
    pairs = [(sounded[(tonic + up) % 12] - middle, belongs[up] - 1 / 12) for up in range(12)]
    spread = (sum(a * a for a, _ in pairs) * sum(b * b for _, b in pairs)) ** .5
    return sum(a * b for a, b in pairs) / spread if spread else 0.0


class Played:
    """Everything that is held on all keyboards, for the phones that show it.

    The keys show at once, the name of the chord a moment later. Only the newest picture counts, so a slow phone is never behind.
    """

    def __init__(self, clock=time.monotonic):
        self.news, self.clock = threading.Condition(), clock
        self.eyes = 0          # How many phones show it
        self.sources = {}      # Who says it: {(channel, note)}. The PC and Live may both hear the same keyboard.
        self.tonality, self.song, self.transpose = Tonality(), None, 0
        self.last, self.next = (), None  # The notes that have the name, and those that get it soon: (notes, new ones, since, when)

    def in_key(self, key, transpose=0):
        """The song is already in concert pitch. MIDI input and the learned key are pre-Pitch."""
        with self.news:
            if (key, transpose) != (self.song, self.transpose):
                self.song, self.transpose = key, transpose
                self.news.notify_all()

    def note(self, source, channel, note, on):
        with self.news:
            held = self.sources.get(source, set())
            self._hold(source, held | {(channel, note)} if on else held - {(channel, note)})

    def hold(self, source, notes):
        """All notes that this source holds now."""
        with self.news:
            self._hold(source, set(notes))

    def quiet(self, source, channel):
        """All notes off on this channel."""
        with self.news:
            self._hold(source, {(on, note) for on, note in self.sources.get(source, ()) if on != channel})

    def gone(self, source):
        """This source says nothing any more."""
        with self.news:
            self._hold(source, set())
            del self.sources[source]

    def clear(self):
        """Lets go of everything, and starts anew."""
        for source in list(self.sources):
            self.hold(source, ())

    def _down(self):
        return {note for held in self.sources.values() for channel, note in held if channel != DRUMS}

    def _hold(self, source, held):
        now, before = self.clock(), self._down()
        self._settle(now, before)
        self.sources[source] = held
        after = self._down()
        if after == before:
            return
        self.tonality.hears(after, now)
        new, old = after - before, before - after
        notes, fresh, since, _ = self.next if self.next and self.next[1] else (before, set(), now, 0)
        if new or fresh:
            # What the hand has just pressed belongs together, also if a finger is up again already. The last chord doesn't belong
            # to it, and mostly it is about to go.
            notes, fresh, since = (notes - (old - fresh)) | new, fresh | new, now if new else since
            self.next = notes, fresh, since, since + (DOWN if notes <= fresh and named(notes)[1] == "chord" else SLOW)
        else:
            self.next = after, set(), now, now + UP
        if not after:
            self.last, self.next = self.next[0] if fresh else self.last, None
        self.news.notify_all()

    def _settle(self, now, down):
        """The notes that wait for their name get it once their time has come."""
        if self.next and now >= self.next[3]:
            self.last = self.next[0]
            self.next = (down, set(), now, now + UP) if down != self.last else None

    def _picture(self):
        now, down = self.clock(), self._down()
        self._settle(now, down)
        # Keep note-off matching and chord timing in raw MIDI space. Shift before reducing to
        # pitch classes so that an inversion that crosses C still has the correct bass.
        up, key = self.transpose, self.song
        if not key:
            learned = self.tonality.key(now)
            key = ((learned[0] + up) % 12, learned[1]) if learned else None
        chord, kind = named((note + up for note in self.last), key)
        return {"on": sorted({(note + up) % 12 for note in down}), "chord": chord, "kind": kind, "held": bool(down), "key": key_name(*key) if key else ""}

    def look(self):
        with self.news:
            return self._picture()

    @contextlib.contextmanager
    def watched(self):
        with self.news:
            self.eyes += 1
        try:
            yield
        finally:
            with self.news:
                self.eyes -= 1

    def events(self, stays, asked=lambda: None, hears=lambda: "yes", quiet=3.0):
        """What one phone hears for as long as it stays. A ping tells silence from a dead line."""
        shown, told = None, 0.0
        with self.watched():
            asked()
            while stays():
                able = hears()
                with self.news:
                    picture = dict(self._picture(), hears=able)
                    left = told + quiet - time.monotonic()
                    if picture == shown and left > 0:
                        self.news.wait(max(.001, min(left, self.next[3] - self.clock())) if self.next else left)
                        continue
                yield "event: ping\ndata: 1\n\n" if picture == shown else f"event: keys\ndata: {json.dumps(picture)}\n\n"
                shown, told = picture, time.monotonic()
