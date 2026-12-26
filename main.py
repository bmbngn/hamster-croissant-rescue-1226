#!/usr/bin/env python3
"""Draw a wordless rescue: a tiny hamster hauling a giant croissant.

Pure-standard-library renderer (zlib/struct PNG writer, hand-rolled shape
rasteriser).  The gag reads in two seconds: an enormous golden croissant
fills the right half of a cozy kitchen counter while a small hamster, red
headband flying, leans back at full stretch on a rope, feet skidding,
sweat flying, dragging its prize off the plate crumb by crumb.  No text,
letters, or numbers appear anywhere in the picture.
"""

import math
import os
import struct
import sys
import zlib
from pathlib import Path

SIZE = 1024

INK = (80, 44, 26)
WALL = (250, 224, 178)
TILE_LINE = (232, 196, 148)
COUNTER = (172, 104, 58)
COUNTER_DARK = (138, 78, 40)
CABINET = (64, 128, 122)
CABINET_DARK = (44, 96, 92)
PASTRY = (232, 150, 52)
PASTRY_DARK = (186, 104, 32)
PASTRY_DEEP = (148, 76, 24)
PASTRY_LIGHT = (252, 196, 96)
FUR = (244, 156, 66)
FUR_DARK = (206, 112, 40)
CREAM = (255, 240, 214)
PINK = (250, 168, 160)
RED = (214, 48, 49)
TEAL = (32, 150, 150)


class Painter:
    """RGB pixel buffer with the handful of shapes this scene needs."""

    def __init__(self):
        self.buf = bytearray(SIZE * SIZE * 3)

    def put(self, x, y, colour, alpha=1.0):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            i = (y * SIZE + x) * 3
            if alpha >= 1.0:
                self.buf[i:i + 3] = bytes(colour)
            else:
                for k in range(3):
                    self.buf[i + k] = round(self.buf[i + k] * (1 - alpha)
                                            + colour[k] * alpha)

    def fill_rect(self, x0, y0, x1, y1, colour, alpha=1.0):
        for y in range(max(0, y0), min(SIZE, y1)):
            for x in range(max(0, x0), min(SIZE, x1)):
                self.put(x, y, colour, alpha)

    def disc(self, cx, cy, rx, ry, colour, alpha=1.0, tilt=0.0):
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        reach = int(math.hypot(rx, ry)) + 2
        for y in range(cy - reach, cy + reach + 1):
            for x in range(cx - reach, cx + reach + 1):
                dx, dy = x - cx, y - cy
                u = dx * cos_t + dy * sin_t
                v = dy * cos_t - dx * sin_t
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.put(x, y, colour, alpha)

    def ring_disc(self, cx, cy, rx, ry, colour, tilt=0.0, grow=7):
        self.disc(cx, cy, rx + grow, ry + grow, INK, tilt=tilt)
        self.disc(cx, cy, rx, ry, colour, tilt=tilt)

    def shape(self, points, colour, alpha=1.0):
        top = min(p[1] for p in points)
        bottom = max(p[1] for p in points)
        for y in range(max(0, top), min(SIZE, bottom + 1)):
            crossings = []
            for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
                if ay <= y < by or by <= y < ay:
                    crossings.append(ax + (y - ay) * (bx - ax) / (by - ay))
            crossings.sort()
            for left, right in zip(crossings[::2], crossings[1::2]):
                for x in range(math.ceil(left), int(right) + 1):
                    self.put(x, y, colour, alpha)

    def stroke(self, points, width, colour, alpha=1.0):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            steps = max(2, int(math.hypot(bx - ax, by - ay) * 2))
            for i in range(steps + 1):
                t = i / steps
                self.disc(round(ax + (bx - ax) * t),
                          round(ay + (by - ay) * t),
                          width / 2, width / 2, colour, alpha)

    def curve(self, p0, p1, p2, width, colour, alpha=1.0):
        points = []
        for i in range(49):
            t = i / 48
            mt = 1 - t
            points.append((round(mt * mt * p0[0] + 2 * mt * t * p1[0]
                                 + t * t * p2[0]),
                           round(mt * mt * p0[1] + 2 * mt * t * p1[1]
                                 + t * t * p2[1])))
        self.stroke(points, width, colour, alpha)

    def arc_stroke(self, cx, cy, rx, ry, start, end, width, colour,
                   alpha=1.0):
        steps = max(10, int(abs(end - start) * max(rx, ry)))
        points = [(round(cx + rx * math.cos(start + (end - start) * i / steps)),
                   round(cy + ry * math.sin(start + (end - start) * i / steps)))
                  for i in range(steps + 1)]
        self.stroke(points, width, colour, alpha)


def kitchen(p):
    p.fill_rect(0, 0, SIZE, 724, WALL)
    for x in range(0, SIZE, 128):                    # backsplash tiles
        p.fill_rect(x, 0, x + 5, 724, TILE_LINE)
    for y in range(0, 724, 128):
        p.fill_rect(0, y, SIZE, y + 5, TILE_LINE)
    # Round window, morning sun and a plant on the sill, top left.
    p.ring_disc(196, 196, 142, 142, (168, 220, 232), grow=12)
    p.disc(140, 140, 46, 46, (255, 214, 84))
    p.fill_rect(188, 62, 204, 330, INK)
    p.fill_rect(62, 188, 330, 204, INK)
    p.disc(250, 286, 62, 30, (110, 178, 92))
    p.shape([(222, 300), (282, 300), (270, 352), (234, 352)], (196, 84, 52))
    # Shelf with jam jars, top right.
    p.fill_rect(646, 238, 1000, 258, COUNTER_DARK)
    for x, colour in ((690, RED), (790, (250, 170, 40)), (890, TEAL)):
        p.fill_rect(x, 150, x + 72, 238, colour)
        p.fill_rect(x - 4, 132, x + 76, 154, INK)
        p.disc(x + 36, 196, 20, 24, CREAM)
    # Counter top and cabinet front below.
    p.fill_rect(0, 724, SIZE, 792, COUNTER)
    p.fill_rect(0, 724, SIZE, 740, (206, 140, 82))
    for x in range(60, SIZE, 190):
        p.stroke([(x, 762), (x + 120, 762)], 6, COUNTER_DARK, 0.7)
    p.fill_rect(0, 792, SIZE, SIZE, CABINET)
    for x in (36, 372, 708):
        p.fill_rect(x, 828, x + 280, 986, CABINET_DARK)
        p.fill_rect(x + 18, 846, x + 262, 968, CABINET)
        p.disc(x + 140, 872, 34, 10, (250, 206, 110))


def croissant(p):
    """The giant prize: overlapping golden segments along a crescent."""
    # Plate first, tipping as the pastry is dragged off it to the left.
    p.disc(706, 728, 320, 52, (90, 50, 30), 0.35)
    p.ring_disc(706, 700, 316, 58, CREAM, grow=7)
    p.disc(706, 698, 258, 42, (214, 232, 230))
    # Segments from the roped left tip up over the fat middle to the
    # curled right tip, sitting down on the plate so the pastry's weight
    # is obvious; each is outlined, shaded, then highlighted.
    segments = [
        (452, 640, 62, 46, 0.70),
        (535, 565, 95, 76, 0.55),
        (640, 510, 128, 104, 0.25),
        (760, 500, 130, 104, -0.05),
        (862, 550, 102, 80, -0.50),
        (920, 640, 62, 48, -0.90),
    ]
    for cx, cy, rx, ry, tilt in segments:
        p.ring_disc(cx, cy, rx, ry, PASTRY, tilt=tilt, grow=8)
    for cx, cy, rx, ry, tilt in segments:
        p.disc(cx - int(rx * 0.22), cy - int(ry * 0.36),
               int(rx * 0.6), int(ry * 0.48), PASTRY_LIGHT, 0.85, tilt)
        # A groove curving across each segment, the way rolled dough
        # separates, rather than a smile-shaped arc along it.
        p.curve((cx - int(rx * 0.62), cy - int(ry * 0.72)),
                (cx - int(rx * 0.1), cy),
                (cx - int(rx * 0.42), cy + int(ry * 0.82)),
                12, PASTRY_DARK, 0.8)
        p.curve((cx + int(rx * 0.34), cy - int(ry * 0.78)),
                (cx + int(rx * 0.72), cy),
                (cx + int(rx * 0.4), cy + int(ry * 0.8)),
                9, PASTRY_DEEP, 0.55)
    # Flaky score marks on the fat middle segments.
    for cx, cy in ((640, 468), (760, 458), (535, 532)):
        p.curve((cx - 52, cy + 18), (cx, cy - 26), (cx + 52, cy + 14),
                10, PASTRY_DEEP, 0.75)
    # Crumbs shaken loose along the drag path.
    for x, y, r in ((430, 706, 13), (500, 716, 10), (566, 700, 12),
                    (626, 722, 9), (388, 724, 9), (690, 706, 8)):
        p.ring_disc(x, y, r, int(r * 0.75), PASTRY_LIGHT, grow=3)


def hamster(p):
    """Tiny rescuer leaning back at full stretch, feet skidding."""
    p.disc(238, 770, 176, 34, (90, 50, 30), 0.4)             # shadow
    # Skid marks behind the braced feet.
    for y in (742, 764):
        p.stroke([(300, y), (428, y - 6)], 9, INK, 0.45)
    # Body tilted away from the croissant, cream belly, stubby tail.
    p.ring_disc(104, 682, 34, 26, CREAM, tilt=0.5, grow=6)
    p.ring_disc(238, 648, 138, 112, FUR, tilt=-0.42, grow=8)
    p.disc(252, 680, 92, 70, CREAM, tilt=-0.42)
    p.disc(190, 590, 66, 44, FUR_DARK, 0.55, tilt=-0.42)
    # Feet planted hard against the counter, toes splayed.
    for cx, cy in ((330, 730), (262, 750)):
        p.ring_disc(cx, cy, 54, 25, FUR, tilt=0.14, grow=6)
        p.disc(cx + 30, cy + 4, 22, 14, PINK, 0.8, tilt=0.14)
    # Head: round, cheek pouches stuffed, ears pinned back.
    p.ring_disc(158, 470, 42, 42, FUR_DARK, grow=6)
    p.disc(158, 470, 22, 22, PINK)
    p.ring_disc(176, 548, 112, 100, FUR, grow=8)
    p.disc(216, 592, 66, 52, CREAM)                          # muzzle/cheek
    p.disc(128, 600, 40, 34, PINK, 0.75)                     # blush
    # Red rescue headband across the crown only, knot tails streaming
    # behind the effort; the ear is redrawn over it so it stays visible.
    p.arc_stroke(176, 548, 110, 98, math.radians(186),
                 math.radians(356), 26, RED)
    p.shape([(78, 500), (18, 452), (34, 522), (70, 548)], RED)
    p.shape([(84, 532), (26, 540), (58, 592), (88, 566)], RED)
    p.disc(80, 520, 18, 18, (168, 32, 34))
    p.ring_disc(112, 462, 38, 38, FUR_DARK, grow=6)
    p.disc(112, 462, 20, 20, PINK)
    # Squeezed-shut eye, straining brow, gritted teeth, pink nose.
    p.stroke([(176, 528), (214, 546), (178, 566)], 13, INK)
    p.stroke([(168, 500), (226, 514)], 14, INK)
    p.ring_disc(262, 574, 17, 13, (232, 96, 110), grow=4)
    p.fill_rect(222, 610, 282, 646, INK)
    p.fill_rect(228, 616, 276, 640, (255, 255, 255))
    for x in (244, 260):
        p.fill_rect(x, 616, x + 5, 640, INK)
    p.fill_rect(228, 626, 276, 631, INK)
    # Whiskers swept back by the strain.
    for dy in (-16, 4, 24):
        p.curve((252, 584 + dy), (180, 560 + dy), (104, 576 + dy),
                5, INK, 0.65)
    # Arms stretched straight out to the rope, paws gripping hard.
    for shoulder, paw in (((292, 596), (404, 584)),
                          ((286, 648), (398, 640))):
        p.stroke([shoulder, paw], 34, INK)
        p.stroke([shoulder, paw], 24, FUR)
        p.ring_disc(paw[0], paw[1], 26, 22, CREAM, grow=5)
    # Sweat drops flying off the effort, kept beside the head so they
    # never read as rain falling from the window above.
    for x, y, r in ((316, 452, 14), (358, 502, 11), (292, 408, 12),
                    (64, 612, 11)):
        p.shape([(x, y - r * 2), (x + r, y + r), (x - r, y + r)],
                (96, 196, 232))
        p.disc(x, y + r // 2, r, r, (96, 196, 232))


def rope(p):
    """Taut rope from the hamster's paws looped round the croissant tip."""
    p.stroke([(404, 584), (466, 622)], 17, INK)
    p.stroke([(404, 584), (466, 622)], 11, (196, 148, 84))
    p.stroke([(398, 640), (462, 648)], 17, INK)
    p.stroke([(398, 640), (462, 648)], 11, (196, 148, 84))
    for t in (0.25, 0.5, 0.75):                              # rope twists
        x = round(404 + 62 * t)
        p.stroke([(x, 578 + round(38 * t)), (x + 8, 596 + round(38 * t))],
                 5, INK, 0.7)
    p.arc_stroke(456, 640, 56, 48, math.radians(-120),
                 math.radians(150), 15, (196, 148, 84))
    p.arc_stroke(456, 640, 56, 48, math.radians(-120),
                 math.radians(150), 6, INK, 0.55)


def render():
    p = Painter()
    kitchen(p)
    croissant(p)
    rope(p)
    hamster(p)
    return p


def encode_png(p):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw.extend(p.buf[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def write_entry(data):
    candidates = []
    if os.environ.get("OUTPUT_PATH"):
        candidates.append(Path(os.environ["OUTPUT_PATH"]))
    candidates.append(Path("/output/entry.png"))
    candidates.append(Path.cwd() / "entry.png")
    last_error = None
    for destination in candidates:
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            return destination
        except OSError as error:
            last_error = error
    raise RuntimeError(f"could not write entry anywhere: {last_error}")


def main():
    data = encode_png(render())
    if len(data) > 1_048_576:
        raise ValueError(f"PNG is {len(data)} bytes, gate allows 1048576")
    destination = write_entry(data)
    print(f"wrote {SIZE}x{SIZE} PNG, {len(data)} bytes, to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
