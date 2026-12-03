#!/usr/bin/env python3
"""
  ┌───────────────────────────────────────────────────────────┐
  │  P I X E L   F O R G E                                    │
  │  every sprite, letter and snowflake in this profile       │
  └───────────────────────────────────────────────────────────┘

  Regenerate all art:      python3 assets/forge.py
  (also re-stamps the README's image links so caches pick up the new art)

  No dependencies. Sprites are hand-placed ASCII grids, text is a hand-made
  5x7 bitmap font, and every SVG is assembled from merged pixel runs so the
  files stay small and razor sharp at any zoom. All art shares one width
  (W art-pixels), so every pixel in the README is the same size.
"""
import hashlib
import math
import os
import random
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
W = 320      # shared art width, in pixels
SCALE = 3    # intrinsic display multiplier (the README stretches to 100%)

# ──────────────────────────────────────────────────────────────── palette ──
INK = '#0b0820'     # outlines
VOID = '#05040d'    # drop shadows
SNOW = '#f4f8ff'
ICE1 = '#cfe4ff'
ICE2 = '#93c2ff'
ICE3 = '#5d8bff'
ICE4 = '#3c55d0'
PINK = '#ff6fae'
PINK2 = '#ffa6cf'
ROSE = '#c2417f'
GOLD = '#ffd36b'
AMBER = '#ff9e4a'
RED = '#ec4452'
CRIMSON = '#9b2348'
MINT = '#7cf2b0'
LEAF = '#3fbf6a'
CYAN = '#5ef2ff'
TEAL = '#24b6d4'
LAV = '#e9e6ff'
LAV2 = '#a99cf0'
PURP = '#6f5fd1'
PURP2 = '#463a96'
PANEL = '#15123a'
PANEL2 = '#100d2c'
SKIN = '#ffe0cc'
SKIN2 = '#f0b49a'
HAIR = '#2a2350'
HAIR2 = '#4b3f8f'

REDUCED = '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'

# ──────────────────────────────────────────────────────────── 5x7 font ──
FONT_SRC = r"""
A
.###.
#...#
#...#
#####
#...#
#...#
#...#

B
####.
#...#
#...#
####.
#...#
#...#
####.

C
.###.
#...#
#....
#....
#....
#...#
.###.

D
####.
#...#
#...#
#...#
#...#
#...#
####.

E
#####
#....
#....
####.
#....
#....
#####

F
#####
#....
#....
####.
#....
#....
#....

G
.###.
#...#
#....
#.###
#...#
#...#
.####

H
#...#
#...#
#...#
#####
#...#
#...#
#...#

I
.###.
..#..
..#..
..#..
..#..
..#..
.###.

J
..###
...#.
...#.
...#.
...#.
#..#.
.##..

K
#...#
#..#.
#.#..
##...
#.#..
#..#.
#...#

L
#....
#....
#....
#....
#....
#....
#####

M
#...#
##.##
#.#.#
#.#.#
#...#
#...#
#...#

N
#...#
#...#
##..#
#.#.#
#..##
#...#
#...#

O
.###.
#...#
#...#
#...#
#...#
#...#
.###.

P
####.
#...#
#...#
####.
#....
#....
#....

Q
.###.
#...#
#...#
#...#
#.#.#
#..#.
.##.#

R
####.
#...#
#...#
####.
#.#..
#..#.
#...#

S
.####
#....
#....
.###.
....#
....#
####.

T
#####
..#..
..#..
..#..
..#..
..#..
..#..

U
#...#
#...#
#...#
#...#
#...#
#...#
.###.

V
#...#
#...#
#...#
#...#
#...#
.#.#.
..#..

W
#...#
#...#
#...#
#.#.#
#.#.#
#.#.#
.#.#.

X
#...#
#...#
.#.#.
..#..
.#.#.
#...#
#...#

Y
#...#
#...#
.#.#.
..#..
..#..
..#..
..#..

Z
#####
....#
...#.
..#..
.#...
#....
#####

0
.###.
#...#
#..##
#.#.#
##..#
#...#
.###.

1
..#..
.##..
..#..
..#..
..#..
..#..
.###.

2
.###.
#...#
....#
...#.
..#..
.#...
#####

3
#####
...#.
..#..
...#.
....#
#...#
.###.

4
...#.
..##.
.#.#.
#..#.
#####
...#.
...#.

5
#####
#....
####.
....#
....#
#...#
.###.

6
..##.
.#...
#....
####.
#...#
#...#
.###.

7
#####
....#
...#.
..#..
.#...
.#...
.#...

8
.###.
#...#
#...#
.###.
#...#
#...#
.###.

9
.###.
#...#
#...#
.####
....#
...#.
.##..

.
.....
.....
.....
.....
.....
.....
..#..

,
.....
.....
.....
.....
.....
..#..
.#...

!
..#..
..#..
..#..
..#..
..#..
.....
..#..

?
.###.
#...#
....#
...#.
..#..
.....
..#..

:
.....
..#..
.....
.....
.....
..#..
.....

-
.....
.....
.....
.###.
.....
.....
.....

+
.....
..#..
..#..
#####
..#..
..#..
.....

/
....#
....#
...#.
..#..
.#...
#....
#....

@
.###.
#...#
#.###
#.#.#
#.###
#....
.####

(
...#.
..#..
.#...
.#...
.#...
..#..
...#.

)
.#...
..#..
...#.
...#.
...#.
..#..
.#...

'
..#..
..#..
.....
.....
.....
.....
.....

*
.....
#.#.#
.###.
#####
.###.
#.#.#
.....

#
.#.#.
#####
.#.#.
.#.#.
.#.#.
#####
.#.#.

>
.#...
..#..
...#.
....#
...#.
..#..
.#...

<
...#.
..#..
.#...
#....
.#...
..#..
...#.

=
.....
.....
#####
.....
#####
.....
.....

_
.....
.....
.....
.....
.....
.....
#####

&
.##..
#..#.
#.#..
.#...
#.#.#
#..#.
.##.#

%
##..#
##..#
...#.
..#..
.#...
#..##
#..##

[
.###.
.#...
.#...
.#...
.#...
.#...
.###.

]
.###.
...#.
...#.
...#.
...#.
...#.
.###.

★
.....
..#..
.###.
#####
.###.
.#.#.
.....

♥
.....
.#.#.
#####
#####
.###.
..#..
.....

▼
.....
.....
#####
.###.
..#..
.....
.....

▶
#....
##...
###..
####.
###..
##...
#....

◀
....#
...##
..###
.####
..###
...##
....#

·
.....
.....
.....
..#..
.....
.....
.....

♪
..##.
..#.#
..#..
..#..
.##..
###..
.#...

~
.....
.....
.#...
#.#.#
...#.
.....
.....

|
..#..
..#..
..#..
..#..
..#..
..#..
..#..
"""


def _parse_font(src):
    glyphs, lines = {}, [l for l in src.strip('\n').split('\n')]
    i = 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        key = lines[i]
        glyphs[key] = lines[i + 1:i + 8]
        i += 8
    glyphs[' '] = ['.....'] * 7
    return glyphs


FONT = _parse_font(FONT_SRC)


def mix(a, b, t):
    """Blend two hex colors into a solid one."""
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(ca, cb))


def tw(s, scale=1):
    """Pixel width of a string in the 5x7 font."""
    return len(s) * 6 * scale - scale


# ───────────────────────────────────────────────────────── pixel buffer ──
class Px:
    """A sparse pixel layer. Later writes win. Colors may carry alpha: '#fff/0.4'."""

    def __init__(self):
        self.p = {}

    def put(self, x, y, c):
        if c is None:
            self.p.pop((int(x), int(y)), None)
        else:
            self.p[(int(x), int(y))] = c

    def get(self, x, y):
        return self.p.get((int(x), int(y)))

    def rect(self, x, y, w, h, c):
        for j in range(int(h)):
            for i in range(int(w)):
                self.put(x + i, y + j, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def disc(self, cx, cy, r, c, test=None):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r:
                    if test is None or test(x, y):
                        self.put(x, y, c)

    def sprite(self, x, y, rows, pal, flip=False, scale=1):
        width = max(len(r) for r in rows)
        for j, row in enumerate(rows):
            row = row.ljust(width, '.')
            if flip:
                row = row[::-1]
            for i, ch in enumerate(row):
                c = pal.get(ch)
                if c:
                    self.rect(x + i * scale, y + j * scale, scale, scale, c)

    def text(self, x, y, s, c, scale=1, shadow=None, off=1):
        if shadow:
            self.text(x + off, y + off, s, shadow, scale)
        cx = x
        for ch in s:
            g = FONT.get(ch) or FONT.get(ch.upper()) or FONT['?']
            for j, row in enumerate(g):
                for i, b in enumerate(row):
                    if b == '#':
                        self.rect(cx + i * scale, y + j * scale, scale, scale, c)
            cx += 6 * scale

    def merge(self, other, dx=0, dy=0):
        for (x, y), c in other.p.items():
            self.put(x + dx, y + dy, c)

    def svg(self, attrs=''):
        by = defaultdict(list)
        for xy, c in self.p.items():
            by[c].append(xy)
        out = []
        for c in sorted(by):
            fill, _, op = c.partition('/')
            o = f' fill-opacity="{op}"' if op else ''
            out.append(f'<path fill="{fill}"{o} d="{_runs(by[c])}"/>')
        a = f' {attrs}' if attrs else ''
        return f'<g{a}>' + ''.join(out) + '</g>'


def _runs(pts):
    """Merge pixels into horizontal runs, then stack identical runs into rects."""
    rows = defaultdict(list)
    for x, y in pts:
        rows[y].append(x)
    spans = {}
    for y, xs in rows.items():
        xs.sort()
        out, s, prev = [], xs[0], xs[0]
        for x in xs[1:]:
            if x == prev + 1:
                prev = x
                continue
            out.append((s, prev - s + 1))
            s = prev = x
        out.append((s, prev - s + 1))
        spans[y] = out
    rects, live = [], {}
    for y in sorted(spans):
        nxt = {}
        for key in spans[y]:
            if key in live and live[key][0] + live[key][1] == y:
                live[key][1] += 1
                nxt[key] = live.pop(key)
            else:
                nxt[key] = [y, 1]
        rects += [(k[0], v[0], k[1], v[1]) for k, v in live.items()]
        live = nxt
    rects += [(k[0], v[0], k[1], v[1]) for k, v in live.items()]
    rects.sort(key=lambda r: (r[1], r[0]))
    return ''.join(f'M{x} {y}h{w}v{h}H{x}z' for x, y, w, h in rects)


def dither(y, x0, x1, c, dash='1 1', off=0):
    """One row of ordered dithering as a dashed stroke: tiny and perfectly regular."""
    o = f' stroke-dashoffset="{off}"' if off else ''
    return f'<path d="M{x0} {y + .5}H{x1}" stroke="{c}" stroke-dasharray="{dash}"{o}/>'


def doc(w, h, body, css='', title=''):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w * SCALE}" height="{h * SCALE}" shape-rendering="crispEdges" '
        f'role="img" aria-label="{title}">'
        f'<title>{title}</title><style>{css}{REDUCED}</style>{body}</svg>\n'
    )


def save(name, content):
    path = os.path.join(HERE, name)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'  ✦ {name:<30} {len(content.encode()) / 1024:6.1f} KB')


def band_fill(px_parts, x, y, w, h, colors):
    """Vertical gradient as stepped bands with dithered seams (returns svg)."""
    out, n = [], len(colors)
    edges = [y + round(i * h / n) for i in range(n + 1)]
    for i, c in enumerate(colors):
        out.append(f'<rect x="{x}" y="{edges[i]}" width="{w}" height="{edges[i + 1] - edges[i]}" fill="{c}"/>')
    for i in range(1, n):
        e = edges[i]
        out.append(dither(e - 2, x, x + w, colors[i], '1 3'))
        out.append(dither(e - 1, x, x + w, colors[i], '1 1', 1))
        out.append(dither(e, x, x + w, colors[i - 1], '1 3', 2))
    px_parts.append(''.join(out))


# ───────────────────────────────────────────────────────── shared bits ──
def rrect(px, x, y, w, h, c, r=2):
    """Rectangle with stepped (pixel-rounded) corners."""
    for j in range(h):
        cut = max(0, r - j, r - (h - 1 - j))
        cut = {0: 0, 1: 1, 2: 1, 3: 2}.get(cut, cut) if r <= 3 else cut
        if r >= 2 and (j == 0 or j == h - 1):
            cut = r
        px.hline(x + cut, y + j, w - 2 * cut, c)


def frame(px, x, y, w, h, fill=PANEL, accent=PINK):
    """A chunky JRPG window."""
    rrect(px, x + 2, y + 2, w, h, VOID, 3)
    rrect(px, x, y, w, h, INK, 3)
    rrect(px, x + 1, y + 1, w - 2, h - 2, LAV, 2)
    px.hline(x + 3, y + 2, w - 6, SNOW)                 # top shine
    px.hline(x + 3, y + h - 3, w - 6, LAV2)             # bottom shade
    rrect(px, x + 3, y + 3, w - 6, h - 6, INK, 1)
    px.rect(x + 4, y + 4, w - 8, h - 8, fill)
    px.hline(x + 4, y + 4, w - 8, PURP2)                # inner bevel
    px.vline(x + 4, y + 4, h - 8, PURP2)
    for cx, cy in ((x + 1, y + 1), (x + w - 6, y + 1), (x + 1, y + h - 6), (x + w - 6, y + h - 6)):
        px.sprite(cx, cy, ['..K..', '.KAK.', 'KAWAK', '.KAK.', '..K..'],
                  {'K': INK, 'A': accent, 'W': SNOW})


def tab(px, x, y, label, accent=PINK, icon=None):
    """A title tab that sits on a frame's top border."""
    w = tw(label) + 10 + (10 if icon else 0)
    rrect(px, x + 1, y + 1, w, 11, VOID, 2)
    rrect(px, x, y, w, 11, INK, 2)
    rrect(px, x + 1, y + 1, w - 2, 9, accent, 1)
    px.hline(x + 2, y + 1, w - 4, mix(accent, SNOW, .5))
    tx = x + 5
    if icon:
        px.sprite(tx, y + 2, icon, {'K': INK, 'W': SNOW})
        tx += 10
    px.text(tx, y + 2, label, INK)
    return w


def sparkle(px, x, y, big=False):
    if big:
        px.sprite(x - 2, y - 2, ['..i..', '..i..', 'iiWii', '..i..', '..i..'], {'i': ICE1, 'W': SNOW})
    else:
        px.sprite(x - 1, y - 1, ['.i.', 'iWi', '.i.'], {'i': ICE2, 'W': SNOW})


def fancy(px, mask, ramp, ext, rng, outline=INK, snowcap=True, icicles=True, hi=SNOW, ledge=7, small=False):
    """Arcade-logo treatment for any pixel mask: bevel, ramp, extrusion,
    outline, a lumpy blanket of snow on top and icicles underneath."""
    mask = set(mask)
    y0 = min(y for _, y in mask)
    y1 = max(y for _, y in mask)
    extr = {}
    for d, col in enumerate(ext, 1):
        for (x, y) in mask:
            q = (x + d, y + d)
            if q not in mask and q not in extr:
                extr[q] = col
    body = mask | set(extr)
    halo = {(x + dx, y + dy) for (x, y) in body for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - body
    for q in halo:
        px.put(*q, outline)
    for q, c in extr.items():
        px.put(*q, c)
    n = len(ramp)
    for (x, y) in mask:
        px.put(x, y, ramp[min(n - 1, int((y - y0) / (y1 - y0 + 1) * n))])
    for (x, y) in mask:
        if (x - 1, y) not in mask:
            px.put(x, y, hi)
        elif (x + 1, y) not in mask and (x + 1, y + 1) in extr:
            px.put(x, y, ramp[-1])
    tips = []
    if snowcap:
        tops = defaultdict(list)
        for (x, y) in mask:
            if (x, y - 1) not in mask:
                tops[y].append(x)
        for y, xs in tops.items():
            for a, b in _spans(xs):
                L = b - a + 1
                if L < ledge:      # only real ledges catch snow, not stair-steps
                    continue
                prof = {}
                lo, hi_ = (a, b) if small else (a - 1, b + 1)
                for x in range(lo, hi_ + 1):
                    t = (x - a + 1) / (L + 1)
                    if small:
                        h = 1 + (0 < x - a < L - 1 and rng.random() < .75)
                    else:
                        h = 1 if x in (a - 1, b + 1) else 2 + (.22 < t < .78) + (L > 12 and .4 < t < .6)
                        if x not in (a - 1, b + 1) and rng.random() < .18:
                            h += 1
                    prof[x] = h
                for x, h in prof.items():
                    for k in range(h):
                        px.put(x, y - k, ICE1 if k == 0 else SNOW)
                    px.put(x, y - h, outline)
                if not small:
                    for x in (a - 2, b + 2):
                        px.put(x, y, outline)
                    px.put(a - 1, y + 1, outline) if (a - 1, y + 1) not in mask else None
                    px.put(b + 1, y + 1, outline) if (b + 1, y + 1) not in mask else None
                for x in range(lo, hi_ + 1):           # close the outline on lumps
                    h = prof[x]
                    for nx in (x - 1, x + 1):
                        if prof.get(nx, 0) < h:
                            for k in range(prof.get(nx, 0) + 1, h + 1):
                                if px.get(nx, y - k + 1) not in (SNOW, ICE1):
                                    px.put(nx, y - k + 1, outline)
    if icicles:
        bottoms = defaultdict(list)
        for (x, y) in body:
            if all((x, y + k) not in body for k in range(1, 7)):
                bottoms[y].append(x)
        used = set()
        for y, xs in sorted(bottoms.items()):
            for a, b in _spans(xs):
                if b - a + 1 < 6:
                    continue
                for x in range(a + 1, b, 1):
                    if any(abs(x - u) < 3 for u in used) or rng.random() < .6:
                        continue
                    used.add(x)
                    L = rng.choice((2, 2, 3, 3, 4))
                    for k in range(1, L + 1):
                        px.put(x, y + k, ICE1 if k < L else SNOW)
                        if k < L:
                            px.put(x - 1, y + k, outline)
                            px.put(x + 1, y + k, outline)
                    px.put(x, y + L + 1, outline)
                    tips.append((x, y + L))
    return tips


def _spans(xs):
    xs = sorted(xs)
    out, s, p = [], xs[0], xs[0]
    for x in xs[1:]:
        if x == p + 1:
            p = x
            continue
        out.append((s, p))
        s = p = x
    out.append((s, p))
    return out


def text_mask(x, y, s, scale):
    pts = []
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT['?'])
        for j, row in enumerate(g):
            for i, b in enumerate(row):
                if b == '#':
                    pts += [(cx + i * scale + a, y + j * scale + bb) for a in range(scale) for bb in range(scale)]
        cx += 6 * scale
    return pts


# ── the main character: a penguin in a black & cream checkered scarf ──
PENGUIN_PAL = {
    'K': INK, 'B': '#2c2945', 'b': '#4d4875', 'd': '#1d1b30',
    'C': '#fff3d9', 'c': '#e6d1a8', 'W': SNOW, 'E': INK, 'P': '#ff8fb5',
    'O': '#ffb347', 'o': '#e07a2e', 'F': '#ffa13d', 'f': '#d9752a',
    'X': '#15121f', 'Y': '#f1dfb6',
    'G': '#cfd0ea', 'g': '#8e8fbf', 'R': PINK,
}
CREAM = PENGUIN_PAL['C']

PENGUIN = [  # 18x23, standing (status card, drawn at 2x)
    "......KKKKKK......",
    "....KKbbBBBBKK....",
    "...KbbBBBBBBBBK...",
    "..KbBBBBBBBBBBBK..",
    "..KBBBCCCCCCBBBK..",
    ".KBBBCCCCCCCCBBBK.",
    ".KBBCCWWCCWWCCBBK.",
    ".KBBCCWECCEWCCBBK.",
    ".KBBCPCCOOCCPCBBK.",
    ".KBBBCCCooCCCBBBK.",
    "..KXYXYXYXYXYXYK..",
    ".KYXYXYXYXYXYXYXK.",
    ".KBdBXYXCCCCCBdBK.",
    "KBBdBYXYCCCCCBdBBK",
    "KBBdBXYXCCCCCBdBBK",
    "KbBdBYXYCCCCCBdBbK",
    ".KBdBYCYCCCCCBdBK.",
    "..KdBCCCCCCCCBdK..",
    "..KBBcCCCCCCcBBK..",
    "...KBBccccccBBK...",
    "....KKKKKKKKKK....",
    "...KFFfK..KfFFK...",
    "...KKKKK..KKKKK...",
]
PENGUIN_BLINK = {6: ".KBBCCCCCCCCCCBBK.", 7: ".KBBCKKCCCCKKCBBK."}
PENGUIN_TALK = {9: ".KBBBCCCKKCCCBBBK.", 10: "..KXYXYXooYXYXYK.."}

PENGUIN_SIT = [  # 16x20, sitting with a laptop (title screen)
    ".....KKKKKK.....",
    "...KKbbBBBBKK...",
    "..KbbBBBBBBBBK..",
    ".KbBBBBBBBBBBBK.",
    ".KBBBCCCCCCBBBK.",
    "KBBBCCCCCCCCBBBK",
    "KBBCWWCCCCWWCBBK",
    "KBBCWECCCCEWCBBK",
    "KBBPCCCOOCCCPBBK",
    "KBBBCCCooCCCBBBK",
    ".KXYXYXYXYXYXYK.",
    "KBYXYXYXYXYXYXBK",
    "KBBGGGGGGGGGGBBK",
    "KbBGgGGGGGGgGBbK",
    "KBBGGGGRRGGGGBBK",
    "KBBGGGGGGGGGGBBK",
    ".KBBCCCCCCCCBBK.",
    "..KKKKKKKKKKKK..",
    "...KFFK..KFFK...",
    "...KKKK..KKKK...",
]


def overlay(rows, patch):
    """Only the rows a patch changes, as a sprite with blank rows elsewhere."""
    return [patch.get(i, '.' * len(r)) for i, r in enumerate(rows)]


# ═══════════════════════════════════════════════════════════════ HERO ══
BOLD = {
    'Y': ["##....##", "##....##", ".##..##.", "..####..", "...##...", "...##...", "...##...", "...##...", "...##..."],
    'U': ["##....##", "##....##", "##....##", "##....##", "##....##", "##....##", "##....##", "###..###", ".######."],
    'K': ["##...###", "##..###.", "##.###..", "#####...", "####....", "#####...", "##.###..", "##..###.", "##...###"],
    'I': ["######", "######", "..##..", "..##..", "..##..", "..##..", "..##..", "######", "######"],
}


def hero():
    H = 180
    rng = random.Random(1225)
    parts, css = [], []

    # ── sky ──
    sky = ['#0b0921', '#100c2c', '#151038', '#1c1445', '#241852', '#2f1c5f',
           '#3d206a', '#4f2473', '#64297a', '#7b2f7e', '#93357f']
    band_fill(parts, 0, 0, W, 130, sky)

    # ── stars ──
    stars = [Px() for _ in range(4)]
    for _ in range(95):
        x, y = rng.randrange(2, W - 2), rng.randrange(2, 112)
        k = rng.random()
        layer = stars[rng.randrange(4)]
        if k < .80:
            layer.put(x, y, rng.choice([SNOW, ICE1, LAV2, LAV2, '#ffe9a8']))
        elif k < .95:
            layer.sprite(x - 1, y - 1, ['.i.', 'iWi', '.i.'], {'i': PURP, 'W': ICE1})
        else:
            sparkle(layer, x, y, big=True)
    parts.append(stars[0].svg())
    for i, d in ((1, 2.4), (2, 3.7), (3, 5.3)):
        parts.append(stars[i].svg(f'class="tw{i}"'))
        css.append(f'.tw{i}{{animation:tw {d}s steps(1) infinite {i * .7}s}}')
    css.append('@keyframes tw{0%,100%{opacity:1}40%{opacity:.25}70%{opacity:.6}}')

    # ── shooting star ──
    ss = Px()
    trail = [SNOW, ICE1, ICE2, ICE3, PURP, PURP2]
    for k, c in enumerate(trail):
        for t in range(2):
            ss.put(-2 * k - t, -k, c)
    parts.append(f'<g class="ss" transform="translate(40 14)">{ss.svg()}</g>')
    css.append('.ss>g{animation:ss 11s linear infinite 3s;opacity:0}'
               '@keyframes ss{0%,86%{transform:translate(0,0);opacity:0}87%{opacity:1}'
               '93%{transform:translate(120px,60px);opacity:1}94%,100%{transform:translate(120px,60px);opacity:0}}')

    # ── moon + halo ──
    mx, my, mr = 276, 34, 11
    moon = Px()
    for r, a in ((24, .05), (19, .06), (15, .08)):
        moon.disc(mx, my, r, f'#ffd9a0/{a}')
    halo = moon.svg()
    moon = Px()
    moon.disc(mx, my, mr, '#fff3d6')
    moon.disc(mx, my, mr, '#f3d39c', test=lambda x, y: (x + .5 - mx + 4) ** 2 + (y + .5 - my + 4) ** 2 > (mr + 1.5) ** 2)
    for cx, cy, r in ((mx + 3, my - 4, 2.2), (mx - 4, my + 3, 1.6), (mx + 5, my + 4, 1.1), (mx - 2, my - 6, 1)):
        moon.disc(cx, cy, r, '#eccb92')
    moon.put(mx - 5, my - 5, SNOW)
    moon.put(mx - 6, my - 3, SNOW)
    parts += [halo, moon.svg()]

    # ── drifting clouds (two copies for a seamless loop) ──
    cl = Px()
    for (x, y, L) in ((10, 40, 46), (120, 26, 34), (200, 46, 60), (262, 30, 30)):
        rows = [(.25, .45, '#8f68b8'), (.08, .82, '#6c4c9f'), (0, 1, '#523b89'), (.3, .55, '#423075')]
        for j, (a, b, c) in enumerate(rows):
            for dx in (0, W):
                cl.hline(x + int(a * L) + dx, y + j, int(b * L), c)
    parts.append(f'<g class="cl">{cl.svg()}</g>')
    css.append('.cl{animation:cl 140s linear infinite}@keyframes cl{to{transform:translateX(-320px)}}')

    # ── title: YUKI ──
    logo = Px()
    s, gap = 4, 8
    widths = [len(BOLD[c][0]) * s for c in 'YUKI']
    total = sum(widths) + gap * 3
    x, y = (W - total) // 2 - 1, 25
    mask = []
    for ch, wd in zip('YUKI', widths):
        for j, row in enumerate(BOLD[ch]):
            for i, b in enumerate(row):
                if b == '#':
                    mask += [(x + i * s + a, y + j * s + c) for a in range(s) for c in range(s)]
        x += wd + gap
    tips = fancy(logo, mask, [SNOW, ICE1, ICE1, ICE2, ICE2, ICE3, ICE4], [PURP, PURP2, '#2a2068'], rng)
    parts.append(logo.svg())
    # twinkles on the logo + icicle tips
    tw_px = Px()
    for (x, y) in ((x0 + 2, 23) for x0 in ((W - total) // 2 + 1, (W - total) // 2 + 126)):
        sparkle(tw_px, x, y, big=True)
    parts.append(tw_px.svg('class="spk"'))
    tip = Px()
    for (x, y) in tips[::2]:
        tip.put(x, y, SNOW)
        tip.put(x, y + 2, ICE1 + '/0.7')
    parts.append(tip.svg('class="drip"'))
    css.append('.spk{animation:spk 2.2s steps(1) infinite}@keyframes spk{0%,100%{opacity:1}50%{opacity:0}}'
               '.drip{animation:drip 3.1s steps(1) infinite}@keyframes drip{0%,70%{opacity:0}71%,100%{opacity:1}}')

    # ── subtitle + PRESS START ──
    t = Px()
    hey = "HEY THERE, I'M"
    t.text((W - tw(hey)) // 2, 8, hey, PINK2, shadow=INK)
    sub = 'SOFTWARE ENGINEER · HANOI, VN'
    t.text((W - tw(sub)) // 2, 75, sub, LAV, shadow=INK)
    parts.append(t.svg())
    ps = Px()
    msg = '▶ PRESS START ◀'
    ps.text((W - tw(msg)) // 2, 90, msg, GOLD, shadow=CRIMSON)
    parts.append(ps.svg('class="ps"'))
    css.append('.ps{animation:ps 1.2s steps(1) infinite}@keyframes ps{0%,100%{opacity:1}55%{opacity:0}}')

    # ── skyline ──
    far, mid = Px(), Px()
    lit, flick = Px(), [Px(), Px()]
    x = -4
    while x < W + 4:
        w = rng.randrange(8, 20)
        center = 70 < x < 250
        top = rng.randrange(104, 118) if center else rng.randrange(96, 114)
        far.rect(x, top, w, 130 - top, '#3a2272')
        far.hline(x, top, w, '#7d68b8')  # snowy rooftops
        x += w + rng.randrange(-2, 3)
    x = -2
    while x < W + 4:
        w = rng.randrange(9, 18)
        center = 66 < x < 252
        top = rng.randrange(110, 122) if center else rng.randrange(102, 118)
        mid.rect(x, top, w, 130 - top, '#231650')
        mid.hline(x, top, w, '#b8b6ea')
        mid.hline(x, top + 1, w, '#5a4c9a')
        for wy in range(top + 3, 126, 3):
            for wx in range(x + 2, x + w - 2, 3):
                r = rng.random()
                if r < .22:
                    lit.rect(wx, wy, 2, 1, rng.choice([GOLD, AMBER, GOLD, '#ffe9a6']))
                elif r < .27:
                    flick[rng.randrange(2)].rect(wx, wy, 2, 1, GOLD)
                else:
                    mid.rect(wx, wy, 2, 1, '#2e2163')
        x += w + rng.randrange(0, 3)
    # landmark towers
    for (tx, tw_, ttop, ant) in ((10, 14, 58, 8), (252, 12, 84, 6), (300, 10, 92, 4)):
        mid.rect(tx, ttop, tw_, 130 - ttop, '#1f1347')
        mid.rect(tx + 2, ttop - 3, tw_ - 4, 3, '#1f1347')
        mid.hline(tx + 2, ttop - 3, tw_ - 4, '#b8b6ea')
        mid.hline(tx, ttop, 2, '#b8b6ea')
        mid.hline(tx + tw_ - 2, ttop, 2, '#b8b6ea')
        mid.vline(tx + tw_ // 2, ttop - 3 - ant, ant, '#3a2c78')
        for wy in range(ttop + 3, 126, 3):
            for wx in range(tx + 2, tx + tw_ - 2, 2):
                if rng.random() < .35:
                    lit.put(wx, wy, rng.choice([GOLD, '#ffe9a6', CYAN]))
                else:
                    mid.put(wx, wy, '#2e2163')
    beacons = Px()
    beacons.put(17, 58 - 3 - 8, RED)
    beacons.put(258, 84 - 3 - 6, RED)
    parts += [far.svg(), mid.svg(), lit.svg(), flick[0].svg('class="f1"'), flick[1].svg('class="f2"'),
              beacons.svg('class="bk"')]
    css.append('.f1{animation:ps 4.3s steps(1) infinite}.f2{animation:ps 6.1s steps(1) infinite 1s}'
               '.bk{animation:bk 1.6s steps(1) infinite}@keyframes bk{0%,100%{opacity:1}30%{opacity:0}}')

    # ── far shore: snowy trees ──
    shore = Px()
    x = -3
    while x < W:
        r = rng.choice((3, 3.5, 4, 4.5))
        cy = 127 - r * .4
        shore.disc(x + r, cy, r, '#170f33')
        shore.disc(x + r, cy, r, '#cdd2f7', test=lambda px_, py: py <= cy - r + 1.4 and px_ < x + r + 1)
        x += int(r * 1.5) + rng.randrange(0, 2)
    shore.rect(0, 128, W, 2, '#120c29')
    parts.append(shore.svg())

    # ── lake ──
    band_fill(parts, 0, 130, W, 30, ['#1e1749', '#191240', '#140e36', '#100b2d'])
    rip = [Px(), Px()]
    for _ in range(70):
        x, y = rng.randrange(0, W), rng.randrange(132, 158)
        rip[rng.randrange(2)].hline(x, y, rng.randrange(2, 7), rng.choice(['#3a2f7a', '#4a3c92', '#2e2566']))
    parts += [rip[0].svg('class="ra"'), rip[1].svg('class="rb"')]
    css.append('.ra{animation:ra 1.8s steps(1) infinite}.rb{animation:ra 1.8s steps(1) infinite .9s}'
               '@keyframes ra{0%,100%{opacity:1}50%{opacity:0}}')
    # moon on the water
    mrA, mrB = Px(), Px()
    rr = random.Random(9)
    for k, yy in enumerate(range(131, 158)):
        if rr.random() < .45:
            continue
        wdt = max(1, round((11 - k * .3) * rr.uniform(.35, 1)))
        jit = rr.choice((-2, -1, 0, 1, 2))
        mrA.hline(mx - wdt // 2 + jit, yy, wdt, '#ffe9b8/0.7')
        mrB.hline(mx - wdt // 2 - jit, yy, max(1, wdt - rr.randrange(0, 3)), '#ffe9b8/0.7')
    # lit windows wobble on the water
    for (x, y), c in list(lit.p.items()):
        if rng.random() < .25:
            ry = 130 + (130 - y) // 2
            if 131 < ry < 157:
                mrA.put(x, ry, c + '/0.4')
                mrB.put(x + 1, ry, c + '/0.4')
    parts += [mrA.svg('class="ra"'), mrB.svg('class="rb"')]

    # ── The Huc bridge + Ngoc Son temple ──
    br = Px()
    deck = {}
    for x in range(-2, 112):
        yy = round(147 - 8 * math.sin(math.pi * (x + 2) / 114))
        deck[x] = yy
        br.put(x, yy, RED)
        br.put(x, yy + 1, CRIMSON)
        br.put(x, yy - 4, RED)
        if x % 4 == 0:
            br.vline(x, yy - 3, 3, CRIMSON)
        if x % 12 == 4:
            br.vline(x, yy + 2, 149 - yy - 2, '#6e1a3a')
    temple = [
        "..........ww..........",
        "....w....KKKK....w....",
        "....wKKKKRRRRKKKKw....",
        "...wKRRRRRRRRRRRRKw...",
        "...w.KKKKKKKKKKKK.w...",
        ".....KYYYGGGGYYYK.....",
        "...wKKKKKKKKKKKKKKw...",
        "..wKRRRRRRRRRRRRRRKw..",
        ".wKKrrrrrrrrrrrrrrKKw.",
        "...KYYDDYYDDYYDDYYK...",
        "...KYYDDYYDDYYDDYYK...",
        "...KYYYYYYYYYYYYYYK...",
    ]
    isle = Px()
    isle.disc(126, 152, 14, '#120c29', test=lambda x, y: y < 151)
    for tx in (108, 113, 139, 143):
        isle.disc(tx, 145, 3.4, '#1a1238')
        isle.disc(tx, 145, 3.4, '#cdd2f7', test=lambda x, y, tx=tx: y < 143)
    isle.sprite(115, 134, temple, {'K': '#3b1430', 'R': '#7a2440', 'r': '#58183a', 'w': '#e6ebff',
                                   'Y': '#f2b25e', 'G': '#fff2c4', 'D': '#9b3a2e'})
    parts += [br.svg(), isle.svg()]
    refA, refB = Px(), Px()
    for (x, y), c in list(br.p.items()) + list(isle.p.items()):
        ry = 2 * 149 - y
        if 149 < ry < 160 and ry % 2 == 0:
            refA.put(x, ry, c + '/0.35')
            refB.put(x + 1, ry, c + '/0.35')
    parts += [refA.svg('class="ra"'), refB.svg('class="rb"')]

    # ── Turtle Tower on its islet ──
    tower = [
        ".......w.......",
        "......wKw......",
        ".....wRRRw.....",
        ".....KYYyK.....",
        ".....KYGyK.....",
        "....wRRRRRw....",
        "....KYYYYyK....",
        "....KYGYGyK....",
        "....KYGYGyK....",
        "...wRRRRRRRw...",
        "...KYYYYYYyK...",
        "...KYGYGYGyK...",
        "...KYGYGYGyK...",
        "...KYYYYYYyK...",
        "..KKKKKKKKKKK..",
    ]
    tt = Px()
    tt.disc(213, 152, 11, '#140d2c', test=lambda x, y: y < 151)
    tt.disc(213, 152, 11, '#cdd2f7', test=lambda x, y: y == 148 and rng.random() < .6)
    tt.disc(222, 146, 2.6, '#1a1238')
    tt.disc(222, 146, 2.6, '#cdd2f7', test=lambda x, y: y < 145)
    tt.sprite(206, 134, tower, {'K': '#4a2a3a', 'Y': '#f6c96a', 'y': '#c98a3e', 'G': '#fff2c4',
                                'R': '#7b3d52', 'w': '#e6ebff'})
    parts.append(tt.svg())
    trA, trB = Px(), Px()
    for (x, y), c in tt.p.items():
        ry = 2 * 149 - y
        if 150 < ry < 160 and ry % 2 == 1 and c in ('#f6c96a', '#fff2c4', '#c98a3e'):
            trA.put(x, ry, '#f6c96a/0.45')
            trB.put(x - 1, ry, '#f6c96a/0.45')
    parts += [trA.svg('class="ra"'), trB.svg('class="rb"')]

    # ── foreground: snowy bank ──
    gnd = Px()
    tops = {}
    for x in range(W):
        tops[x] = 160 + round(1.2 * math.sin(x / 9) + .8 * math.sin(x / 23 + 1))
        gnd.put(x, tops[x], '#eef2ff')
        gnd.rect(x, tops[x] + 1, 1, 3, '#c6cdf6')
        gnd.rect(x, tops[x] + 4, 1, 8, '#a9b1ec')
        gnd.rect(x, tops[x] + 12, 1, H - tops[x] - 12, '#9198dc')
    for x in range(0, W, 2):  # dither seams
        gnd.put(x + (tops[x] % 2), tops[x] + 4, '#c6cdf6')
        gnd.put(x + 1, tops[x] + 12, '#a9b1ec')
    fx, fy = 0, 174  # footprints wandering to the bench
    while fx < 52:
        gnd.put(fx, fy, '#7c84cc')
        gnd.put(fx + 2, fy - 2, '#7c84cc')
        fx += 5
        fy += rng.choice((-1, 0, 0, 1)) if 168 < fy < 176 else 0
    parts.append(gnd.svg())

    # lamp glow
    lx, ly = 31, 116
    glow = Px()
    for r, a in ((26, .05), (19, .06), (13, .08), (8, .1)):
        glow.disc(lx, ly + 2, r, f'#ffd36b/{a}')
    pool = Px()
    for r, a in ((22, .10), (14, .12)):
        for yy in range(160, 176):
            for xx in range(lx - r, lx + r):
                if ((xx - lx) / r) ** 2 + ((yy - 166) / (r * .32)) ** 2 <= 1 and yy >= tops.get(xx, 160):
                    pool.put(xx, yy, f'#ffd36b/{a}')
    parts.append(f'<g class="lamp">{glow.svg()}{pool.svg()}</g>')
    css.append('.lamp{animation:lamp 7s steps(1) infinite}@keyframes lamp{0%,100%{opacity:1}92%{opacity:.55}94%{opacity:1}96%{opacity:.7}}')

    props = Px()
    # lamp post
    props.sprite(lx - 3, ly - 3, [
        "..wwww.",
        ".wKKKKw",
        ".KdddK.",
        "KYYYYYK",
        "KYwwwYK",
        "KYYYYYK",
        ".KdddK.",
        "...K...",
    ], {'K': INK, 'd': '#3a2c6a', 'Y': GOLD, 'w': SNOW})
    props.rect(lx - 1, ly + 5, 2, 166 - ly - 5, '#2a2050')
    props.vline(lx - 1, ly + 5, 166 - ly - 5, '#4a3c88')
    props.rect(lx - 3, 164, 6, 3, '#2a2050')
    props.hline(lx - 3, 164, 6, '#4a3c88')
    # bench back
    bx = 46
    props.rect(bx, 152, 26, 2, '#5a2f45')
    props.hline(bx, 152, 26, '#eef2ff')
    props.rect(bx, 156, 26, 2, '#5a2f45')
    props.vline(bx + 2, 152, 14, '#3e1f33')
    props.vline(bx + 23, 152, 14, '#3e1f33')
    parts.append(props.svg())

    seat = Px()
    seat.rect(bx - 1, 164, 28, 2, '#7a4560')
    seat.hline(bx - 1, 164, 28, '#eef2ff')
    seat.vline(bx + 1, 166, 4, '#3e1f33')
    seat.vline(bx + 24, 166, 4, '#3e1f33')
    seat.hline(bx - 2, 170, 30, '#7c84cc')
    parts.append(seat.svg())
    # the penguin, coding in the snow
    ch = Px()
    ch.sprite(51, 148, PENGUIN_SIT, PENGUIN_PAL)
    parts.append(ch.svg())
    face = Px()
    for yy in range(154, 158):
        for xx in range(53, 65):
            if ch.get(xx, yy) == CREAM:
                face.put(xx, yy, CYAN + '/0.1')
    parts.append(face.svg('class="scr"'))
    css.append('.scr{animation:ps 2.6s steps(1) infinite}')
    # thought bubble with code
    bub = Px()
    rrect(bub, 66, 130, 25, 13, INK, 2)
    rrect(bub, 67, 131, 23, 11, SNOW, 1)
    bub.text(69, 133, '</>', PURP)
    bub.rect(66, 145, 2, 2, SNOW)
    bub.put(64, 147, SNOW)
    parts.append(bub.svg('class="bub"'))
    css.append('.bub{animation:bub 6s steps(1) infinite}@keyframes bub{0%,45%{opacity:0}46%,92%{opacity:1}93%,100%{opacity:0}}')

    # snowman
    sm = Px()
    sm.disc(292, 160, 7.5, '#4a4f9a')
    sm.disc(292, 160, 6.5, SNOW)
    sm.disc(292, 160, 6.5, ICE1, test=lambda x, y: x + y > 292 + 160 + 3)
    sm.disc(292, 148, 5.5, '#4a4f9a')
    sm.disc(292, 148, 4.5, SNOW)
    sm.disc(292, 148, 4.5, ICE1, test=lambda x, y: x + y > 292 + 148 + 2)
    sm.put(290, 147, INK)
    sm.put(294, 147, INK)
    sm.hline(293, 149, 3, AMBER)
    sm.put(296, 149, '#ff7a2a')
    sm.rect(287, 152, 11, 2, PINK)
    sm.rect(295, 154, 2, 4, PINK)
    sm.hline(287, 152, 11, PINK2)
    sm.rect(288, 139, 9, 2, INK)
    sm.rect(289, 133, 7, 6, INK)
    sm.hline(289, 137, 7, PINK)
    sm.hline(288, 138, 9, '#22184a')
    for x, y in ((284, 157), (283, 156), (282, 155), (281, 154)):
        sm.put(x, y, '#6b3f3a')
    for x, y in ((300, 157), (301, 156), (302, 155), (303, 154), (302, 153)):
        sm.put(x, y, '#6b3f3a')
    sm.put(292, 158, INK)
    sm.put(292, 161, INK)
    sm.hline(285, 168, 15, '#7c84cc')
    parts.append(sm.svg())

    # yukiusagi — a little snow bunny
    bun = Px()
    bun.sprite(150, 163, [
        "..gG.gG..",
        "...gG.g..",
        "..KKKKK..",
        ".KwwwwwK.",
        "KwwrwwwiK",
        "KwwwwwiiK",
        ".KKKKKKK.",
    ], {'g': LEAF, 'G': '#2b8a4a', 'K': '#4a4f9a', 'w': SNOW, 'i': ICE1, 'r': RED})
    bun.hline(151, 170, 8, '#7c84cc')
    parts.append(bun.svg('class="hop"'))
    css.append('.hop{animation:hop 2.4s steps(1) infinite}@keyframes hop{0%,80%,100%{transform:none}85%,95%{transform:translateY(-2px)}90%{transform:translateY(-3px)}}')

    # ── falling snow: three parallax layers, each a seamless tile ──
    def flakes(n, size, colors, seed):
        r = random.Random(seed)
        f = Px()
        for _ in range(n):
            x, y = r.randrange(0, W), r.randrange(0, H)
            c = r.choice(colors)
            for dy in (0, -H):
                if size == 1:
                    f.put(x, y + dy, c)
                elif size == 2:
                    f.rect(x, y + dy, 2, 2, c)
                else:
                    f.sprite(x - 1, y + dy - 1, ['.i.', 'iWi', '.i.'], {'i': ICE1, 'W': SNOW})
        return f.svg()
    for i, (n, size, cols, dur, sway) in enumerate((
            (70, 1, [LAV2, '#8478d8'], 26, 3), (55, 1, [SNOW, ICE1], 15, 5), (16, 3, [SNOW], 9, 7))):
        parts.append(f'<g class="sw{i}"><g class="sn{i}">{flakes(n, size, cols, 50 + i)}</g></g>')
        css.append(f'.sn{i}{{animation:fall {dur}s linear infinite}}'
                   f'.sw{i}{{animation:sway{i} {dur / 3:.1f}s ease-in-out infinite alternate}}'
                   f'@keyframes sway{i}{{from{{transform:translateX(-{sway}px)}}to{{transform:translateX({sway}px)}}}}')
    css.append(f'@keyframes fall{{from{{transform:translateY(0)}}to{{transform:translateY({H}px)}}}}')

    # 1px ink border so the scene sits as a 'screen' on light and dark pages
    parts.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="none" stroke="{INK}"/>')

    save('hero.svg', doc(W, H, ''.join(parts), ''.join(css),
                         'YUKI — pixel-art title screen: a snowy night at Hoan Kiem Lake, Hanoi'))


# ═════════════════════════════════════════════════════════════ DIALOG ══
def typewriter(clip_id, x, y, w, h, start, n, step, cycle):
    """A clip rect that reveals a line one glyph at a time (SMIL, stepped)."""
    vals, keys = ['0'], ['0']
    for i in range(1, n + 1):
        vals.append(str(min(w, i * 6)))
        keys.append(f'{(start + i * step) / cycle:.4f}')
    vals.insert(1, '0')
    keys.insert(1, f'{start / cycle:.4f}')
    return (f'<clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{w}" height="{h}">'
            f'<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" '
            f'values="{";".join(vals)}" keyTimes="{";".join(keys)}"/></rect></clipPath>')


def rich(px, x, y, segs, shadow=INK):
    for txt, col in segs:
        px.text(x, y, txt, col, shadow=shadow)
        x += 6 * len(txt)


# ═════════════════════════════════════════════════════════════ STATUS ══
def bar(px, x, y, w, col, col2):
    rrect(px, x, y, w, 8, INK, 1)
    px.rect(x + 1, y + 1, w - 2, 6, '#1d1747')
    for k in range(x + 4, x + w - 1, 4):
        px.vline(k, y + 1, 6, '#15113a')


def bar_fill(cls, x, y, w, col, col2, frames, cycle, static):
    """An animated bar fill: frames = [(t_seconds, fraction), ...] (stepped, 4px chunks)."""
    inner = w - 2

    def wd(f):
        return max(0, min(inner, round(f * inner / 4) * 4))
    vals = ';'.join(str(wd(f)) for _, f in frames)
    keys = ';'.join(f'{t / cycle:.4f}' for t, _ in frames)
    anim = (f'<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" '
            f'values="{vals}" keyTimes="{keys}"/>')
    return (f'<clipPath id="{cls}"><rect x="{x + 1}" y="{y + 1}" width="{wd(static)}" height="6">{anim}</rect></clipPath>'
            f'<g clip-path="url(#{cls})"><rect x="{x + 1}" y="{y + 1}" width="{inner}" height="6" fill="{col}"/>'
            f'<rect x="{x + 1}" y="{y + 1}" width="{inner}" height="2" fill="{col2}"/>'
            f'<path d="M{x + 1} {y + 6.5}H{x + w - 1}" stroke="#000" stroke-opacity=".25"/>'
            + ''.join(f'<rect x="{k}" y="{y + 1}" width="1" height="6" fill="#000" fill-opacity=".22"/>'
                      for k in range(x + 4, x + w - 1, 4))
            + '</g>')


def status():
    """The one info card: penguin, a line of dialogue, the facts, and three bars."""
    H = 172
    parts, css = [], []
    ui = Px()
    frame(ui, 4, 8, 312, 160)
    tab(ui, 14, 2, 'STATUS', CYAN, icon=['.KK.KK.', 'KWWKWWK', 'KWWWWWK', '.KWWWK.', '..KWK..', '...K...'])
    # pedestal: a little window onto the snowy night
    px0, py0, pw, ph, floor = 14, 20, 80, 138, 104
    rrect(ui, px0, py0, pw, ph, INK, 2)
    rrect(ui, px0 + 1, py0 + 1, pw - 2, ph - 2, PURP2, 1)
    ui.rect(px0 + 2, py0 + 2, pw - 4, floor - py0 - 2, '#1e1850')
    for yy in range(py0 + 2, floor, 2):
        ui.hline(px0 + 2, yy, pw - 4, '#211a58')
    ui.rect(px0 + 2, floor, pw - 4, py0 + ph - floor - 2, '#2a2166')
    ui.hline(px0 + 2, floor, pw - 4, LAV2)
    for k in range(px0 + 2, px0 + pw - 2, 8):
        ui.vline(k, floor + 1, py0 + ph - floor - 3, '#251d5c')
    for i, (txt, col, sh) in enumerate((('YUKI', SNOW, INK), ('@KYOKOXDEV', PINK2, INK), ('LV ??', GOLD, CRIMSON))):
        ui.text(54 - tw(txt) // 2, floor + 8 + i * 12, txt, col, shadow=sh)
    # speech bubble, tail pointing at the penguin
    bx0, by0, bw, bh = 104, 17, 202, 29
    rrect(ui, bx0 + 1, by0 + 1, bw, bh, VOID, 2)
    rrect(ui, bx0, by0, bw, bh, INK, 2)
    rrect(ui, bx0 + 1, by0 + 1, bw - 2, bh - 2, LAV, 1)
    ui.rect(bx0 + 2, by0 + 2, bw - 4, bh - 4, PANEL2)
    ui.sprite(bx0 - 4, by0 + 9, ['....KLP', '..KKLPP', 'KKLLPPP', '..KKLPP', '....KLP'], {'K': INK, 'L': LAV, 'P': PANEL2})
    # facts
    rows = [('CLASS', [('SOFTWARE ENGINEER', SNOW)]),
            ('GUILD', [('SLTECHSOLUTIONS', PINK)]),
            ('RANK', [('LEAD DEV', GOLD)]),
            ('SCHOOL', [('THUYLOI UNIVERSITY', SNOW)]),
            ('HOME', [('HANOI, VIETNAM', SNOW)]),
            ('CLOCK', [('UTC+07:00', ICE2)])]
    for i, (lab, segs) in enumerate(rows):
        y = 55 + i * 11
        ui.text(104, y, lab, LAV2)
        ui.text(104 + 6 * 7, y, '·', PURP)
        rich(ui, 104 + 6 * 8, y, segs)
    ui.hline(104, 123, 202, PURP2)
    for k in range(104, 306, 4):
        ui.put(k, 123, PURP)
    barx, barw = 128, 116
    labels = [('HP', PINK, 'CAFFEINE'), ('MP', ICE2, 'SLEEP'), ('EXP', GOLD, 'NEXT LV')]
    for i, (lab, col, note) in enumerate(labels):
        y = 129 + i * 11
        ui.text(104, y, lab, col, shadow=INK)
        bar(ui, barx, y - 1, barw, col, col)
        ui.text(barx + barw + 6, y, note, LAV2)
    parts.append(ui.svg())

    spot = Px()
    for r in (30, 22, 15):
        spot.disc(54, floor, r, '#c9b8ff/0.06', test=lambda x, y: y < floor and px0 + 1 < x < px0 + pw - 2)
    parts.append(spot.svg())
    # gentle snowfall inside the pedestal window (seamless tile)
    win_h = floor - py0 - 2
    fl = Px()
    rr = random.Random(77)
    for _ in range(14):
        x, y = rr.randrange(px0 + 3, px0 + pw - 3), rr.randrange(0, win_h)
        for dy in (0, -win_h):
            fl.put(x, py0 + 2 + y + dy, rr.choice([SNOW, ICE1, LAV2]))
    parts.append(f'<clipPath id="pw"><rect x="{px0 + 2}" y="{py0 + 2}" width="{pw - 4}" height="{win_h}"/></clipPath>'
                 f'<g clip-path="url(#pw)"><g class="pfall">{fl.svg()}</g></g>')
    css.append(f'.pfall{{animation:pfall 9s linear infinite}}@keyframes pfall{{to{{transform:translateY({win_h}px)}}}}')

    # the penguin (2x), bobbing, blinking, and talking while the bubble types
    sx, sy = 54 - 18, floor - 46
    shadow = Px()
    for xx in range(sx + 4, sx + 33):
        shadow.put(xx, floor - 1, INK + '/0.5')
    parts.append(shadow.svg())
    pen, blink, talk = Px(), Px(), Px()
    pen.sprite(sx, sy, PENGUIN, PENGUIN_PAL, scale=2)
    blink.sprite(sx, sy, overlay(PENGUIN, PENGUIN_BLINK), PENGUIN_PAL, scale=2)
    talk.sprite(sx, sy, overlay(PENGUIN, PENGUIN_TALK), PENGUIN_PAL, scale=2)
    parts.append(f'<g class="bob">{pen.svg()}{blink.svg('class="blink"')}{talk.svg('class="talk"')}</g>')
    css.append('.bob{animation:bob 1s steps(1) infinite}@keyframes bob{0%,100%{transform:none}50%{transform:translateY(-2px)}}'
               '.blink{opacity:0;animation:blink 4.7s steps(1) infinite}'
               '@keyframes blink{0%,93%{opacity:0}94%,97%{opacity:1}98%,100%{opacity:0}}')
    sp = Px()
    sparkle(sp, 24, 30, True)
    sparkle(sp, 84, 50)
    parts.append(sp.svg('class="spk"'))
    css.append('.spk{animation:spk 2.2s steps(1) infinite}@keyframes spk{0%,100%{opacity:1}50%{opacity:0}}')

    # dialogue, typed out
    lines = [[('* ', PINK), ('STUDENT BY DAY,', SNOW)],
             [('SHIPPING SIDE PROJECTS BY ', SNOW), ('NIGHT', ICE2), ('.', SNOW)]]
    cycle, step, t = 10.0, .055, .4
    spans = []
    for i, segs in enumerate(lines):
        n = sum(len(a) for a, _ in segs)
        y = by0 + 6 + i * 11
        clip = typewriter(f'c{i}', bx0 + 6, y - 1, n * 6 + 2, 10, t, n, step, cycle)
        line = Px()
        rich(line, bx0 + 6, y, segs)
        parts.append(clip + line.svg(f'clip-path="url(#c{i})"'))
        spans.append((t, t + n * step))
        t += n * step + .35
    kf = ['0%{opacity:0}']
    for a, b in spans:
        k, on = a, True
        while k < b:
            kf.append(f'{k / cycle * 100:.2f}%{{opacity:{1 if on else 0}}}')
            on = not on
            k += .13
        kf.append(f'{b / cycle * 100:.2f}%{{opacity:0}}')
    css.append('.talk{opacity:0;animation:talk %ss steps(1) infinite}@keyframes talk{%s}' % (cycle, ''.join(kf)))
    nxt = Px()
    nxt.text(bx0 + bw - 13, by0 + 6, '▼', GOLD, shadow=CRIMSON)
    parts.append(nxt.svg('class="nxt"'))
    css.append('.nxt{animation:nxt .8s steps(1) infinite}@keyframes nxt{0%,100%{transform:none}50%{transform:translateY(2px)}}')

    # bars: caffeine drains then a refill gulp; sleep stays sadly low; exp grinds to a level-up
    cyc = 12
    hp = [(0, .95)] + [(t * .5, .95 - t * .028) for t in range(1, 22)] + [(11.2, 1.0), (11.6, .95)]
    parts.append(bar_fill('hp', barx, 128, barw, PINK, PINK2, hp, cyc, .8))
    mp = [(0, .17), (3, .14), (6, .17), (9, .14)]
    parts.append(bar_fill('mp', barx, 139, barw, ICE3, ICE2, mp, cyc, .17))
    xp = [(0, 0)] + [(t * .4, t * .4 / 9.6) for t in range(1, 25)] + [(9.6, 1.0)]
    parts.append(bar_fill('xp', barx, 150, barw, GOLD, '#fff2c4', xp, cyc, .7))
    low = Px()
    low.text(barx + barw + 6 + 6 * 6, 140, 'LOW!', RED, shadow=INK)
    parts.append(low.svg('class="low"'))
    lvl = Px()
    rrect(lvl, barx + 30, 145, 56, 13, INK, 2)
    rrect(lvl, barx + 31, 146, 54, 11, GOLD, 1)
    lvl.text(barx + 35, 148, 'LV UP!', CRIMSON)
    parts.append(lvl.svg('class="lvl"'))
    css.append('.low{animation:ps 1s steps(1) infinite}@keyframes ps{0%,100%{opacity:1}55%{opacity:0}}'
               '.lvl{opacity:0;animation:lvl 12s steps(1) infinite}'
               '@keyframes lvl{0%,79%{opacity:0}80%,83%{opacity:1}84%,86%{opacity:0}87%,96%{opacity:1}97%,100%{opacity:0}}')
    save('status.svg', doc(W, H, ''.join(parts), ''.join(css),
                           'Yuki (@kyokoxdev), a penguin in a black and cream scarf: student by day, shipping side '
                           'projects by night. Class: Software Engineer. Guild: SLTechSolutions. Rank: Lead Dev. '
                           'School: Thuyloi University. Home: Hanoi, Vietnam. Clock: UTC+07:00'))


# ══════════════════════════════════════════════════════════ INVENTORY ══
MINI = {'T': ['###', '.#.', '.#.', '.#.', '.#.'], 'S': ['.##', '#..', '.#.', '..#', '##.'],
        'J': ['###', '..#', '..#', '#.#', '.#.']}


def _outline(px, c=INK):
    pts = set(px.p)
    for (x, y) in list(pts):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in pts:
                px.put(*q, c)
    return px


def _mini(px, x, y, word, c):
    for ch in word:
        px.sprite(x, y, MINI[ch], {'#': c})
        x += 4


def icon(name):
    i = Px()
    if name in ('ts', 'js'):
        bg, fg, hi = ('#3178c6', SNOW, '#5b9be6') if name == 'ts' else ('#f7df1e', '#1b1a10', '#fff38a')
        rrect(i, 1, 1, 14, 14, bg, 1)
        i.hline(2, 1, 12, hi)
        i.vline(1, 2, 12, hi)
        _mini(i, 7, 9, 'TS' if name == 'ts' else 'JS', fg)
        if name == 'ts':
            i.rect(7, 9, 3, 1, fg)
    elif name == 'next':
        i.disc(8, 8, 7.2, SNOW)
        i.disc(8, 8, 7.2, '#c9c9d6', test=lambda x, y: x + y > 19)
        for k in range(7):
            i.put(5, 4 + k, '#0a0a0a')
            i.put(5 + round(k * 5 / 6), 4 + k, '#0a0a0a')
        for k in range(4):
            i.put(10, 4 + k, '#0a0a0a' if k < 2 else '#55555f')
    elif name == 'react':
        for ang in (0, 60, 120):
            a = math.radians(ang)
            for t in range(0, 360, 2):
                u = math.radians(t)
                ex, ey = 7.6 * math.cos(u), 2.7 * math.sin(u)
                x = 7.5 + ex * math.cos(a) - ey * math.sin(a)
                y = 7.5 + ex * math.sin(a) + ey * math.cos(a)
                i.put(round(x), round(y), '#61dafb')
        for (x, y) in list(i.p):
            if (x - 7.5) ** 2 + (y - 7.5) ** 2 < 6.5:
                i.put(x, y, None)
        i.rect(7, 6, 2, 4, '#61dafb')
        i.rect(6, 7, 4, 2, '#61dafb')
        i.put(7, 7, SNOW)
    elif name == 'node':
        def inside(x, y, r):
            dx, dy = abs(x + .5 - 8), abs(y + .5 - 8)
            return dx <= r * .87 and dy <= r - dx * .577
        for y in range(16):
            for x in range(16):
                if inside(x, y, 7.8):
                    i.put(x, y, '#3e863d' if x >= 8 else '#5fa04e')
                if inside(x, y, 4.4):
                    i.put(x, y, '#8cc84b' if x < 8 else '#6cb33f')
        i.put(5, 6, SNOW)
        i.put(6, 5, SNOW)
    elif name == 'prisma':
        A, B, C = (8.5, 0.5), (1.5, 12.5), (12.5, 15.5)

        def tri(p, a, b, c):
            def s(p1, p2, p3):
                return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
            d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
            return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
        for y in range(16):
            for x in range(16):
                p = (x + .5, y + .5)
                if tri(p, A, B, C):
                    i.put(x, y, '#5a67d8')
                if tri(p, A, B, (7.5, 13.2)):
                    i.put(x, y, LAV)
        for k in range(14):
            i.put(round(8.5 + (12.5 - 8.5) * k / 13 - .5), round(.5 + 15 * k / 13 - .5), SNOW)
    elif name == 'sqlite':
        for y in range(3, 14):
            i.hline(2, y, 12, '#0f80cc')
            i.put(3, y, '#4fb3f0')
        for yy in (6, 10):
            for x in range(2, 14):
                i.put(x, yy + (1 if 4 < x < 11 else 0), '#0a5a90')
        i.disc(8, 3, 6, '#7fd0ff', test=lambda x, y: abs(y + .5 - 3) <= 1.6)
        i.hline(4, 2, 8, '#bfe8ff')
        i.hline(4, 14, 8, '#0f80cc')
    elif name == 'git':
        for y in range(16):
            for x in range(16):
                if abs(x + .5 - 8) + abs(y + .5 - 8) <= 7.6:
                    i.put(x, y, '#f05032')
        i.hline(2, 8, 2, '#ff7a5c')
        for k in range(4, 12):
            i.put(6, k, SNOW)
        for (x, y) in ((7, 6), (8, 7)):
            i.put(x, y, SNOW)
        for (x, y) in ((5, 4), (5, 10), (9, 8)):
            i.rect(x, y, 2, 2, SNOW)
    return _outline(i)


ITEMS = [
    ('ts', 'TYPESCRIPT', '#5b9be6', 'WEAPON', 'A BLADE FORGED FROM PURE TYPES.', '+10 CONFIDENCE WHILE REFACTORING.'),
    ('js', 'JAVASCRIPT', '#f7df1e', 'SCROLL', 'AN ANCIENT AND CHAOTIC SCROLL.', 'WORKS IN EVERY BROWSER. MOSTLY.'),
    ('next', 'NEXT.JS', SNOW, 'PORTAL', 'A GATE BETWEEN SERVER AND CLIENT.', 'RENDERS THE PAGE BEFORE YOU ASK.'),
    ('react', 'REACT', '#61dafb', 'CHARM', 'AN ATOMIC CHARM OF COMPONENTS.', 'RE-RENDERS WHENEVER STATE SHIFTS.'),
    ('node', 'NODE.JS', '#8cc84b', 'GEM', 'A GLOWING GREEN HEX GEM.', 'LETS JS ROAM OUTSIDE THE BROWSER.'),
    ('prisma', 'PRISMA', LAV2, 'CRYSTAL', 'A CRYSTAL PRISM OF THE DEEP.', 'REFRACTS SQL INTO TYPE-SAFE QUERIES.'),
    ('sqlite', 'SQLITE', '#4fb3f0', 'VAULT', 'A POCKET-SIZED TREASURE VAULT.', 'AN ENTIRE DATABASE IN ONE FILE.'),
    ('git', 'GIT', '#f05032', 'RELIC', 'A TIME MACHINE FOR CODE.', 'BRANCH. COMMIT. REWIND. REPEAT.'),
]


def inventory():
    H = 116
    parts, css = [], []
    ui = Px()
    frame(ui, 4, 8, 312, 104, accent=GOLD)
    tab(ui, 14, 2, 'INVENTORY', GOLD, icon=['.KKKKK.', 'KWKKKWK', 'KWWWWWK', 'KWKWKWK', 'KWWWWWK', '.KKKKK.'])
    cnt = 'ITEMS 8/8'
    ui.text(302 - tw(cnt), 14, cnt, LAV2)
    slot, gap = 26, 10
    x0 = (W - (8 * slot + 7 * gap)) // 2
    sy = 27
    for k, it in enumerate(ITEMS):
        sx = x0 + k * (slot + gap)
        rrect(ui, sx, sy, slot, slot, INK, 2)
        ui.rect(sx + 1, sy + 1, slot - 2, slot - 2, '#2a2166')
        ui.hline(sx + 2, sy + 1, slot - 4, '#120e30')
        ui.vline(sx + 1, sy + 2, slot - 4, '#120e30')
        ui.hline(sx + 2, sy + slot - 2, slot - 4, '#4a3c96')
        ui.vline(sx + slot - 2, sy + 2, slot - 4, '#4a3c96')
        ui.put(sx + 3, sy + 3, '#3a2f80')
        ui.merge(icon(it[0]), sx + 5, sy + 5)
    # description box
    rrect(ui, 14, 62, 292, 42, INK, 2)
    rrect(ui, 15, 63, 290, 40, PURP2, 1)
    ui.rect(16, 64, 288, 38, '#0f0c29')
    parts.append(ui.svg())

    cycle, n = 16.0, len(ITEMS)
    seg = 100 / n
    # cursor hops between slots
    cur = Px()
    for (cx, cy, rows) in ((-3, -3, ['KKKKK', 'KYYYK', 'KYKKK', 'KYK..', 'KKK..']),
                           (slot - 2, -3, ['KKKKK', 'KYYYK', 'KKKYK', '..KYK', '..KKK']),
                           (-3, slot - 2, ['KKK..', 'KYK..', 'KYKKK', 'KYYYK', 'KKKKK']),
                           (slot - 2, slot - 2, ['..KKK', '..KYK', 'KKKYK', 'KYYYK', 'KKKKK'])):
        cur.sprite(x0 + cx, sy + cy, rows, {'K': INK, 'Y': GOLD})
    cur.sprite(x0 + slot // 2 - 3, sy - 8, ['KKKKKKK', 'KYYYYYK', '.KYYYK.', '..KYK..', '...K...'], {'K': INK, 'Y': GOLD})
    kf = ''.join(f'{k * seg:.3f}%{{transform:translateX({k * (slot + gap)}px)}}' for k in range(n))
    parts.append(f'<g class="cur"><g class="pulse">{cur.svg()}</g></g>')
    css.append(f'.cur{{animation:cur {cycle}s steps(1) infinite}}@keyframes cur{{{kf}100%{{transform:translateX({(n - 1) * (slot + gap)}px)}}}}'
               '.pulse{animation:pulse .6s steps(1) infinite}@keyframes pulse{0%,100%{transform:none}50%{transform:translateY(-1px)}}')
    # descriptions, one visible at a time
    for k, (_, name, col, kind, l1, l2) in enumerate(ITEMS):
        d = Px()
        d.text(22, 69, name, col, shadow=INK)
        tag = f'[{kind}]'
        d.text(22 + tw(name) + 8, 69, tag, LAV2)
        stars = '★★★★★'
        d.text(298 - tw(stars), 69, stars, GOLD, shadow=CRIMSON)
        d.hline(22, 79, 276, '#241d55')
        d.text(22, 83, l1, SNOW)
        d.text(22, 93, l2, ICE2)
        a, b = k * seg, (k + 1) * seg
        if k == 0:
            kfs = f'0%,{b - .01:.3f}%{{opacity:1}}{b:.3f}%,100%{{opacity:0}}'
        else:
            kfs = f'0%,{a - .01:.3f}%{{opacity:0}}{a:.3f}%,{b - .01:.3f}%{{opacity:1}}{b:.3f}%,100%{{opacity:0}}'
        parts.append(d.svg(f'class="d{k}"'))
        base = '' if k == 0 else 'opacity:0;'   # static fallback: first item only
        css.append(f'.d{k}{{{base}animation:d{k} {cycle}s steps(1) infinite}}@keyframes d{k}{{{kfs}}}')
    save('inventory.svg', doc(W, H, ''.join(parts), ''.join(css),
                              'Inventory — tech stack: ' + ', '.join(it[1].title() for it in ITEMS)))


# ════════════════════════════════════════════════════════════ DIVIDER ══
BUNNY = ["..gG.gG..", "...gG.g..", "..KKKKK..", ".KwwwwwK.", "KwwrwwwiK", "KwwwwwiiK", ".KKKKKKK."]


def divider():
    H = 22
    parts, css = [], []
    g = Px()
    rng = random.Random(3)
    for x in range(W):
        top = 16 + round(.9 * math.sin(x / 7) + .7 * math.sin(x / 19 + 2))
        g.put(x, top - 1, '#7c84cc')
        g.put(x, top, SNOW)
        g.rect(x, top + 1, 1, 2, '#c6cdf6')
        g.rect(x, top + 3, 1, H - top - 3, '#a9b1ec')
        if x % 2 == 0:
            g.put(x + (top % 2), top + 3, '#c6cdf6')
    for tx in (18, 120, 214, 300):
        g.sprite(tx - 4, 5, [
            "....w....", "...wKw...", "...KgK...", "..wwgww..", "..KgggK..", ".wwgggww.",
            ".KgggggK.", "wwggggggw", "KKKKgKKKK", "....n....", "....n...."], {
            'K': '#1b3d3a', 'g': '#2f6b4f', 'w': SNOW, 'n': '#5a3a3a'})
    parts.append(g.svg())
    b = Px()
    b.sprite(0, 10, BUNNY, {'g': LEAF, 'G': '#2b8a4a', 'K': '#4a4f9a', 'w': SNOW, 'i': ICE1, 'r': RED}, flip=True)
    parts.append(f'<g class="run"><g class="jump">{b.svg()}</g></g>')
    css.append('.run{animation:run 14s linear infinite}@keyframes run{from{transform:translateX(-12px)}to{transform:translateX(330px)}}'
               '.jump{animation:jump .7s infinite}'
               '@keyframes jump{0%,100%{transform:none;animation-timing-function:ease-out}50%{transform:translateY(-5px);animation-timing-function:ease-in}}')
    save('divider.svg', doc(W, H, ''.join(parts), ''.join(css), 'A snow bunny hops across a snowy path'))


# ═════════════════════════════════════════════════════════ HIGHSCORES ══
def trophy():
    t = Px()
    t.sprite(0, 0, ['.KKKKKKK.', 'KYYYYYYwK', 'KYKYYYYYK', 'KYYYYYYYK', '.KYYYYYK.', '..KYYYK..', '...KYK...',
                    '..KKYKK..', '.KYYYYYK.', '.KKKKKKK.'], {'K': INK, 'Y': GOLD, 'w': SNOW})
    return t


def snake():
    """A little pixel snake, built from rounded squares like the commit snake itself."""
    s_ = Px()
    for i, (x, cy, sz) in enumerate(((0, 6, 3), (4, 5, 4), (9, 5, 5), (15, 4, 5))):
        c = mix(ROSE, PINK, i / 3)
        y = cy - sz // 2
        rrect(s_, x, y, sz, sz, c, 1 if sz > 3 else 0)
        s_.hline(x + 1, y + sz - 1, sz - 2, mix(c, INK, .3))
        s_.put(x + 1, y + 1, mix(c, SNOW, .5))
    rrect(s_, 21, 1, 7, 7, PINK, 1)
    s_.hline(22, 7, 5, mix(PINK, INK, .3))
    s_.hline(22, 2, 3, PINK2)
    s_.rect(25, 3, 2, 2, SNOW)
    s_.put(26, 4, INK)
    s_.hline(28, 5, 2, RED)
    s_.put(30, 4, RED)
    s_.put(30, 6, RED)
    return _outline(s_)


def commits():
    """A scrap of contribution graph, one cell already eaten."""
    c = Px()
    cells = [[ICE4, SNOW, ICE3], [ICE2, None, ICE3]]
    for j, row in enumerate(cells):
        for i, col in enumerate(row):
            if col:
                c.rect(i * 6, j * 6 + 1, 5, 5, INK)
                c.rect(i * 6 + 1, j * 6 + 2, 3, 3, col)
                c.put(i * 6 + 1, j * 6 + 2, mix(col, SNOW, .6))
            else:
                c.rect(i * 6 + 1, j * 6 + 2, 3, 3, '#2a2166')
    return c


def banner(name, label, title, colors=(GOLD, '#fff2c4', AMBER), ext=(CRIMSON, '#5a1838'), left=None, right=None):
    H = 30
    rng = random.Random(len(label))
    p = Px()
    sw = tw(label, 2)
    x = (W - sw) // 2
    fancy(p, text_mask(x, 10, label, 2), [SNOW, colors[1], colors[0], colors[0], colors[2]],
          list(ext), rng, ledge=4, small=True)
    left, right = left or trophy(), right or trophy()
    lw = max(a for a, _ in left.p) + 1
    p.merge(left, x - 13 - lw, 10)
    p.merge(right, x + sw + 13, 10)
    sp = Px()
    sparkle(sp, x - 19 - lw, 8, True)
    sparkle(sp, x + sw + 30, 22, True)
    sparkle(sp, x + sw // 2, 4)
    css = ('.spk{animation:spk 1.8s steps(1) infinite}@keyframes spk{0%,100%{opacity:1}50%{opacity:0}}')
    save(name, doc(W, H, p.svg() + sp.svg('class="spk"'), css, title))


# ══════════════════════════════════════════════════════════ PROJECTS ══
def rocket():
    r = Px()
    r.sprite(0, 0, ["....K....", "...KWK...", "..KWWWK..", "..KWCWK..", "..KWWWK..", ".KKWWWKK.",
                    "KRKWWWKRK", "KKKKKKKKK", "...KOK...", "....O...."],
             {'K': INK, 'W': SNOW, 'C': CYAN, 'R': PINK, 'O': AMBER})
    return r


def star():
    t = Px()
    t.sprite(0, 0, ["....K....", "...KYK...", "KKKKYKKKK", "KYYYwYYYK", ".KYYYYYK.", "..KYYYK..",
                    ".KYYKYYK.", "KYK...KYK", "KK.....KK"], {'K': INK, 'Y': GOLD, 'w': SNOW})
    return t


def picon(kind):
    """Original 16x16 item art for each project card."""
    i = Px()
    if kind == 'handheld':
        i.sprite(0, 4, [
            ".KKKKKKKKKKKKKK.",
            "KPPPKKKKKKKKCCCK",
            "KPdPKssssssKCCCK",
            "KPPPKsuusssKCdCK",
            "KPPPKssssssKdCdK",
            "KPdPKggggggKCdCK",
            "KPPPKKKKKKKKCCCK",
            ".KKKKKKKKKKKKKK.",
        ], {'K': INK, 'P': PINK, 'C': CYAN, 's': ICE2, 'u': SNOW, 'g': LEAF, 'd': INK})
    elif kind == 'cog':
        for y in range(16):
            for x in range(16):
                dx, dy = x + .5 - 8, y + .5 - 8
                r = math.hypot(dx, dy)
                ang = (math.degrees(math.atan2(dy, dx)) + 360) % 45
                tooth = abs(ang - 22.5) < 10
                if r <= 5.3 or (r <= 7.4 and tooth):
                    if r >= 2.4:
                        i.put(x, y, '#dea584' if dx + dy < 2 else '#b0784e')
        i.put(5, 5, '#f6d2b0')
        i.put(6, 4, '#f6d2b0')
    elif kind == 'vault':
        rrect(i, 1, 1, 14, 13, '#8e8fbf', 1)
        i.hline(2, 1, 12, '#c9cbe8')
        i.vline(1, 2, 11, '#c9cbe8')
        i.hline(2, 13, 12, '#5d5f94')
        i.disc(8, 7.5, 4.6, '#5d5f94')
        i.disc(8, 7.5, 3.6, '#dfe0f4')
        i.hline(6, 7, 5, '#5d5f94')
        i.vline(8, 5, 5, '#5d5f94')
        i.put(8, 7, GOLD)
        i.rect(2, 4, 1, 2, INK)
        i.rect(2, 10, 1, 2, INK)
        i.rect(2, 14, 3, 1, '#5d5f94')
        i.rect(11, 14, 3, 1, '#5d5f94')
        i.disc(13, 12.5, 2.4, GOLD)
        i.put(12, 11, '#fff2c4')
    elif kind == 'bug':
        i.sprite(0, 0, [
            "...K......K.....",
            "....K....K......",
            ".....KKKK.......",
            "....KddddK......",
            ".K.KddeedeK.K...",
            "..KRRRKRRRRK....",
            "KKRRwRKRRRRRKK..",
            "..RRRRKRddRR....",
            "KKRddRKRddRRKK..",
            "..RddRKRRRRR....",
            "KKRRRRKRRRRRKK..",
            "...RRRKRRRR.....",
            "....RRKRRR......",
            ".....KKK........",
        ], {'K': INK, 'd': '#2a1f3d', 'e': SNOW, 'R': RED, 'w': '#ff9aa2'})
        i.sprite(9, 9, ["..KK.", ".KLLK", "KLLK.", "LLK..", "LK..."], {'K': INK, 'L': LAV})
    return _outline(i)


PROJECTS = [
    dict(slug='mw2nx', url='https://github.com/kyokoxdev/mw2nx', name='MW2NX', tag='SWITCH PORT',
         lang='C / C++', accent=PINK, icon='handheld',
         desc=['MODERN WARFARE 2 FOR', 'THE NINTENDO SWITCH,', 'RECOMPILED FROM XBOX', '360. RUNS NATIVELY.'],
         alt='mw2nx: Modern Warfare 2 for the Nintendo Switch, statically recompiled from the Xbox 360 to run natively. C and C++.'),
    dict(slug='iw4l-nx', url='https://github.com/kyokoxdev/iw4L-nx', name='IW4L-NX', tag='SWITCH PORT · WIP',
         lang='RUST', accent='#dea584', icon='cog',
         desc=['OPEN-SOURCE MW2 ENGINE', 'IN RUST + BEVY. LOADS', 'YOUR OWN GAME FILES,', 'PORTED TO SWITCH.'],
         alt='iw4L-nx: an open-source Modern Warfare 2 runtime in Rust and Bevy, being ported to Nintendo Switch homebrew.'),
    dict(slug='cs2vault', url='https://github.com/kyokoxdev/CS2Vault', name='CS2VAULT', tag='MARKET DASHBOARD',
         lang='TYPESCRIPT', accent=GOLD, icon='vault',
         desc=['COUNTER-STRIKE 2 SKIN', 'MARKET TRACKER: LIVE', 'PRICES, PORTFOLIO AND', 'AI MARKET ANALYSIS.'],
         alt='CS2Vault: a Counter-Strike 2 skin market dashboard with live prices, portfolio tracking and AI market analysis. Next.js, TypeScript, Prisma.'),
    dict(slug='llm-static-repair', url='https://github.com/kyokoxdev/llm-static-repair', name='LLM-STATIC-REPAIR',
         tag='AUTO BUG FIXER', lang='PYTHON', accent=MINT, icon='bug',
         desc=['STATIC ANALYSIS + LLM:', 'FINDS BUGS, WRITES THE', 'PATCH, TESTS IT, THEN', 'OPENS A PULL REQUEST.'],
         alt='llm-static-repair: static analysis plus an LLM that finds bugs, writes patches, verifies them with tests and opens a pull request. Python.'),
]
CARD_W, CARD_H = 156, 112


def project_card(pj):
    parts, css = [], []
    ui = Px()
    frame(ui, 2, 7, CARD_W - 6, CARD_H - 11, accent=pj['accent'])
    tab(ui, 10, 1, pj['lang'], pj['accent'])
    rrect(ui, 12, 18, 24, 24, INK, 2)
    ui.rect(13, 19, 22, 22, '#2a2166')
    ui.hline(14, 19, 20, '#120e30')
    ui.vline(13, 20, 20, '#120e30')
    ui.hline(14, 40, 20, '#4a3c96')
    ui.vline(34, 20, 20, '#4a3c96')
    ui.merge(picon(pj['icon']), 16, 22)
    ui.text(42, 21, pj['name'], SNOW, shadow=INK)
    ui.text(42, 32, pj['tag'], pj['accent'])
    for k in range(12, 144, 3):
        ui.put(k, 47, PURP2)
    for n, line in enumerate(pj['desc']):
        ui.text(12, 52 + n * 10, line, SNOW if n % 2 == 0 else LAV)
    parts.append(ui.svg())
    go = Px()
    go.text(12, 93, '▶ VIEW REPO', GOLD, shadow=CRIMSON)
    parts.append(go.svg('class="go"'))
    css.append('.go{animation:go 1.4s steps(1) infinite}@keyframes go{0%,100%{opacity:1}60%{opacity:.35}}')
    save(f'projects/{pj["slug"]}.svg', doc(CARD_W, CARD_H, ''.join(parts), ''.join(css), pj['alt']))


def projects():
    os.makedirs(os.path.join(HERE, 'projects'), exist_ok=True)
    banner('featured.svg', 'FEATURED PROJECTS', 'Featured projects', (MINT, '#d6ffe9', '#2fbf7a'),
           ('#1f6b55', '#123d33'), left=rocket(), right=star())
    for pj in PROJECTS:
        project_card(pj)


# ═══════════════════════════════════════════════════════════════ MAIL ══
def mail():
    w, H = 140, 26
    p = Px()
    rrect(p, 3, 4, w - 6, 19, VOID, 3)
    rrect(p, 1, 2, w - 6, 19, INK, 3)
    rrect(p, 2, 3, w - 8, 17, PINK, 2)
    p.hline(4, 3, w - 12, PINK2)
    p.hline(4, 4, w - 12, PINK2)
    p.hline(4, 18, w - 12, ROSE)
    p.vline(2, 5, 12, PINK2)
    env = ['KKKKKKKKKKK', 'KwKiiiiiKwK', 'KiwKiiiKwiK', 'KiiwKKKwiiK', 'KiiiwwwiiiK', 'KiiiiiiiiiK', 'KKKKKKKKKKK']
    p.sprite(12, 8, env, {'K': INK, 'w': SNOW, 'i': LAV})
    label = 'SEND MAIL'
    p.text(30, 8, label, INK)
    arr = Px()
    arr.text(w - 22, 8, '▶', INK)
    css = '.arr{animation:arr .9s steps(1) infinite}@keyframes arr{0%,100%{transform:none}50%{transform:translateX(2px)}}'
    save('mail.svg', doc(w, H, p.svg() + arr.svg('class="arr"'), css, 'Send mail to kyokoxdev'))


# ═════════════════════════════════════════════════════════════ CREDITS ══
def credits():
    H = 132
    rng = random.Random(42)
    parts, css = [], []
    band_fill(parts, 0, 0, W, H, ['#0b0921', '#100c2c', '#17113b', '#1f1548', '#2a1957', '#3a1e66'])
    st = [Px(), Px()]
    for _ in range(50):
        st[rng.randrange(2)].put(rng.randrange(W), rng.randrange(H - 20), rng.choice([SNOW, ICE1, LAV2]))
    parts += [st[0].svg('class="tw1"'), st[1].svg('class="tw2"')]
    css.append('.tw1{animation:tw 2.6s steps(1) infinite}.tw2{animation:tw 3.9s steps(1) infinite 1s}'
               '@keyframes tw{0%,100%{opacity:1}50%{opacity:.3}}')
    t = Px()
    title = 'THANKS FOR PLAYING!'
    fancy(t, text_mask((W - tw(title, 2)) // 2, 12, title, 2),
          [SNOW, ICE1, PINK2, PINK, PINK, ROSE], [CRIMSON, '#4a1238'], rng, ledge=4, small=True)
    parts.append(t.svg())
    # credits window
    bx, by, bw, bh = 40, 40, 240, 62
    box = Px()
    rrect(box, bx + 2, by + 2, bw, bh, VOID, 3)
    rrect(box, bx, by, bw, bh, INK, 3)
    rrect(box, bx + 1, by + 1, bw - 2, bh - 2, LAV2, 2)
    rrect(box, bx + 2, by + 2, bw - 4, bh - 4, INK, 1)
    box.rect(bx + 3, by + 3, bw - 6, bh - 6, '#0f0c29')
    parts.append(box.svg())
    roll = [('- STAFF -', None, PINK), ('', None, None),
            ('DIRECTOR', 'YUKI', None), ('PROGRAMMING', 'YUKI', None), ('PIXEL ART', 'TINY SQUARES', None),
            ('DEBUGGING', 'YUKI, AT 3 AM', None), ('FUEL', 'CA PHE SUA DA', None),
            ('SNOW', 'IMPORTED TO HANOI', None), ('', None, None),
            ('SPECIAL THANKS', 'YOU ★', None), ('', None, None),
            ('SEE YOU NEXT COMMIT!', None, GOLD)]
    r = Px()
    lw = 34
    for k, (a, b, c) in enumerate(roll):
        y = k * 10
        if b is None:
            if a:
                r.text((W - tw(a)) // 2, y, a, c, shadow=INK)
            continue
        dots = '.' * (lw - len(a) - len(b) - 2)
        x = (W - tw(' ' * lw)) // 2
        r.text(x, y, a, LAV2)
        r.text(x + 6 * (len(a) + 1), y, dots, PURP2)
        r.text(x + 6 * (lw - len(b)), y, b, GOLD if '★' in b else SNOW, shadow=INK)
    span = len(roll) * 10
    parts.append(f'<clipPath id="win"><rect x="{bx + 3}" y="{by + 3}" width="{bw - 6}" height="{bh - 6}"/></clipPath>'
                 f'<g clip-path="url(#win)"><g class="roll">{r.svg()}</g></g>')
    css.append(f'.roll{{transform:translateY({by + 8}px);animation:roll 18s linear infinite -5.5s}}'
               f'@keyframes roll{{from{{transform:translateY({by + bh}px)}}to{{transform:translateY({by - span}px)}}}}')
    # snowy ground + our hero waving goodbye
    g = Px()
    for x in range(W):
        top = H - 14 + round(1.1 * math.sin(x / 11) + .6 * math.sin(x / 5))
        g.put(x, top, '#eef2ff')
        g.rect(x, top + 1, 1, 4, '#c6cdf6')
        g.rect(x, top + 5, 1, H - top - 5, '#a9b1ec')
    parts.append(g.svg())
    foot = Px()
    msg = 'MADE WITH ♥ & PIXELS IN HANOI · 2026'
    foot.text((W - tw(msg)) // 2, H - 9, msg, '#4a4f9a')
    parts.append(foot.svg())
    ps = Px()
    m2 = '★ THANKS FOR STOPPING BY ★'
    ps.text((W - tw(m2)) // 2, by + bh + 6, m2, GOLD, shadow=CRIMSON)
    parts.append(ps.svg('class="ps"'))
    css.append('.ps{animation:ps 1.4s steps(1) infinite}@keyframes ps{0%,100%{opacity:1}55%{opacity:0}}')
    for side, x in ((False, 14), (True, 290)):
        b = Px()
        b.sprite(x, H - 22, BUNNY, {'g': LEAF, 'G': '#2b8a4a', 'K': '#4a4f9a', 'w': SNOW, 'i': ICE1, 'r': RED}, flip=not side)
        parts.append(b.svg(f'class="hop{int(side)}"'))
    css.append('.hop0{animation:hop 1.6s steps(1) infinite}.hop1{animation:hop 1.6s steps(1) infinite .8s}'
               '@keyframes hop{0%,60%,100%{transform:none}70%,90%{transform:translateY(-2px)}80%{transform:translateY(-4px)}}')
    parts.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="none" stroke="{INK}"/>')
    save('credits.svg', doc(W, H, ''.join(parts), ''.join(css),
                            'Thanks for playing! Staff roll — director, programming, debugging: Yuki. Special thanks: you.'))



def stamp_readme():
    """Tag every asset link in the README with a hash of the file (?v=1a2b3c4d), so
    browsers and GitHub's 5-minute image cache fetch new art as soon as it lands."""
    readme = os.path.join(HERE, os.pardir, 'README.md')
    with open(readme, encoding='utf-8') as f:
        text = f.read()

    def tag(m):
        path = os.path.join(HERE, m.group(1))
        if not os.path.exists(path):
            return m.group(0)
        with open(path, 'rb') as f:
            v = hashlib.sha1(f.read()).hexdigest()[:8]
        return f'src="assets/{m.group(1)}?v={v}"'
    new = re.sub(r'src="assets/([^"?]+\.svg)(?:\?v=[0-9a-f]+)?"', tag, text)
    if new != text:
        with open(readme, 'w', encoding='utf-8') as f:
            f.write(new)
    print('  ✦ README.md image links stamped')


if __name__ == '__main__':
    print('pixel forge ✦ smelting pixels…')
    hero()
    status()
    inventory()
    divider()
    banner('highscores.svg', 'HIGH SCORES', 'High scores')
    projects()
    banner('contributions.svg', 'CONTRIBUTIONS', 'Contributions', (ICE2, ICE1, ICE3), (PURP, PURP2),
           left=snake(), right=commits())
    mail()
    credits()
    stamp_readme()
