"""The moves of a finished video on the processor, through a small library in Rust. Its source is in scripts/move.

FFmpeg can do them too, and does wherever this library is missing or gives other pictures than it should. Its way takes most of the
time of a video on a PC without a graphics card that can help. Mover looks like cover_card.Card, so cover_maker.py takes either.
"""

import ctypes
import os
from pathlib import Path
import sys

import numpy as np

NAME = {"nt": "thirdhand_move.dll"}.get(os.name, "libthirdhand_move.dylib" if sys.platform == "darwin" else "libthirdhand_move.so")
PLACES = Path(__file__).resolve().parent, Path(__file__).resolve().parent / "move" / "target" / "release"
VERSION = 1
NEAR = 2  # Of 255, as for a graphics card.


def library():
    """Raises an OSError if it isn't here or doesn't fit this PC."""
    file = next((place / NAME for place in PLACES if (place / NAME).is_file()), None)
    if file is None:
        raise OSError("The library is not here.")
    found = ctypes.CDLL(str(file))
    found.thirdhand_move_version.restype = found.thirdhand_move.restype = ctypes.c_uint32
    size, part, place = ctypes.c_uint32, ctypes.c_float, ctypes.c_void_p
    found.thirdhand_move.argtypes = place, size, size, place, size, size, part, part, part, size
    if found.thirdhand_move_version() != VERSION:
        raise OSError("The library is of another version.")
    return found


def weights(film, fit, zoom, aim):
    """What the library does along one side of a picture, once more in numpy: a row for each pixel of the video."""
    long = film / zoom
    step = long / fit
    wide = max(1, step)
    middle = (film - long) * aim + (np.arange(fit)[:, None] + .5) * step - .5
    away = (np.arange(film)[None] - middle) / wide
    parts = np.where(np.abs(away) < 3, np.sinc(away) * np.sinc(away / 3), 0)
    return parts / parts.sum(1, keepdims=True)


class Mover:
    """Raises an error if this PC can't use the library, or if it makes other pictures than numpy."""

    def __init__(self, size, fit, threads):
        self.size, self.fit, self.threads = tuple(size), tuple(fit), threads
        self.library = library()
        if any(n < 2 or n % 2 for n in (*size, *fit)):
            raise OSError("The library moves only pictures with even sides.")
        self._prove()
        self.out = np.empty(fit[0] * fit[1] * 3 // 2, np.uint8)

    def _prove(self):
        """A small picture with fine and coarse places. What fits this processor or not shows at once."""
        (wide, high), (w, h) = (96, 64), (32, 20)
        data = np.random.default_rng(0).integers(0, 256, wide * high * 3 // 2, np.uint8)
        data[:data.size // 2] = np.repeat(data[:data.size // 32 + 1], 16)[:data.size // 2]
        planes, at = [], 0
        for less in (1, 2, 2):
            a, b = wide // less, high // less
            plane = data[at:at + a * b].reshape(b, a).astype(float)
            at += a * b
            planes.append((weights(b, h // less, 1.37, .6) @ plane @ weights(a, w // less, 1.37, .4).T).ravel())
        wanted, out = np.concatenate(planes).clip(0, 255), np.empty(w * h * 3 // 2, np.uint8)
        self._call(data, (wide, high), out, (w, h), 1.37, (.4, .6))
        if np.abs(out - wanted).max() > NEAR:
            raise OSError("The library gives other pictures.")

    def _call(self, data, size, out, fit, zoom, aim):
        if not self.library.thirdhand_move(data.ctypes.data, *size, out.ctypes.data, *fit, zoom, *aim, self.threads):
            raise OSError("The library refused the picture.")

    def move(self, data, zoom, aim):
        """One picture as FFmpeg writes it (yuv420p), moved in like cover_plan.edges(): the finished one, ready for FFmpeg."""
        out = np.empty_like(self.out)  # The last one may still be on its way.
        self._call(data, self.size, out, self.fit, zoom, aim)
        return [out]
