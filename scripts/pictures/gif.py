"""Writes drawn pictures as a small moving GIF. Flat colours and thin coloured lines stay exact, and only what changes is written."""
import struct

import numpy as np
from PIL import GifImagePlugin, Image


def rgb(value):
    return [value >> 16 & 255, value >> 8 & 255, value & 255]


def packed(image):
    a = np.asarray(image.convert("RGB"), dtype=np.uint32)
    return a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]


def table_for(frames, colors):
    """The colours of a whole film: flat areas and thin coloured lines as they are, and a mix for the rest."""
    def strength(value):
        return max(rgb(value)) - min(rgb(value))
    seen, count = np.unique(np.concatenate([f.ravel() for f in frames[::max(1, len(frames) // 14)]]), return_counts=True)
    order = np.argsort(-count)
    flat = [int(seen[i]) for i in order[:60] if count[i] > count.sum() / 4000]
    first, many = np.unique(frames[0], return_counts=True)
    flat += [int(v) for v, n in sorted(zip(first, many), key=lambda pair: -pair[1]) if n > 40 and strength(int(v)) > 60 and int(v) not in flat][:40]
    left = [(int(seen[i]), int(count[i])) for i in order if int(seen[i]) not in set(flat)]
    room = colors - 1 - len(flat)
    if not left or room < 1:
        return np.array([rgb(v) for v in flat], dtype=np.int32)
    weight = np.repeat(np.array([v for v, _ in left], dtype=np.uint32), [(1 + strength(v) // 48) * max(1, min(40, n // 60)) for v, n in left])
    weight = np.resize(weight[:512 * 512], (512, 512))
    rest = Image.fromarray(np.stack([weight >> 16 & 255, weight >> 8 & 255, weight & 255], -1).astype(np.uint8))
    mixed = rest.quantize(room, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).getpalette()[:3 * room]
    return np.array([rgb(v) for v in flat] + [mixed[i:i + 3] for i in range(0, len(mixed), 3)], dtype=np.int32)


def nearest(frame, table):
    """The number of the closest colour for every point."""
    values, back = np.unique(frame, return_inverse=True)
    c = np.stack([values >> 16 & 255, values >> 8 & 255, values & 255], -1).astype(np.int32)
    near = np.concatenate([np.argmin(((c[i:i + 4096, None] - table[None]) ** 2 * [3, 6, 2]).sum(-1), 1) for i in range(0, len(c), 4096)])
    return near[back].reshape(frame.shape).astype(np.uint8)


def write(path, images, times, colors=160, mask=None):
    """images: Pillow pictures of one size. times: when each begins, in seconds, and at last the end. One picture alone becomes a PNG.
    mask: a grey picture, dark where nothing shows."""
    frames, at = [packed(im) for im in images], [round(100 * t) for t in times]
    table = table_for(frames, colors)
    clear, inside = len(table), np.asarray(mask) >= 128 if mask is not None else np.ones(frames[0].shape, bool)
    full = np.zeros((1 << max(1, int(np.ceil(np.log2(clear + 1)))), 3), np.uint8)
    full[:clear] = table
    shown = [np.where(inside, nearest(f, table), clear).astype(np.uint8) for f in frames]
    if len(shown) == 1:
        one = Image.fromarray(shown[0])
        one.putpalette(full.tobytes())
        one.save(path.with_suffix(".png"), transparency=clear, optimize=True)
        return
    h, w = shown[0].shape
    data = [b"GIF89a" + struct.pack("<HHBBB", w, h, 0xF0 | int(np.log2(len(full))) - 1, 0, 0) + full.tobytes(),
            b"\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00"]  # Again and again
    for n, now in enumerate(shown):
        x = y = 0
        part = now
        if n:
            same = now == shown[n - 1]
            rows, columns = np.where(~same.all(1))[0], np.where(~same.all(0))[0]
            part = np.full((1, 1), clear, np.uint8)
            if len(rows):
                y, x = int(rows[0]), int(columns[0])
                cut = np.s_[y:rows[-1] + 1, x:columns[-1] + 1]
                part = np.where(same[cut], clear, now[cut]).astype(np.uint8)
        image = Image.fromarray(part)
        image.putpalette(full.tobytes())
        data.append(b"\x21\xf9\x04" + struct.pack("<BHB", 1 << 2 | 1, at[n + 1] - at[n], clear) + b"\x00")
        data += [block for block in GifImagePlugin.getdata(image, (x, y)) if not block.startswith(b"\x21\xf9")]
    path.write_bytes(b"".join(data) + b"\x3b")
    film = Image.open(path)
    for n in (0, len(images) // 2, len(images) - 1):  # What a browser shows has to be what was drawn.
        film.seek(n)
        off = np.abs(np.asarray(film.convert("RGB"), np.int32) - np.asarray(images[n].convert("RGB"), np.int32)).max(-1)[inside].mean()
        assert off < 1, (path.name, n, off)
