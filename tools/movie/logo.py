"""The series logo of the opening movie (TKOPEN.AVI) in English: "Tokimeki Memorial / Drama Series".

The lettering is drawn here as round pen strokes in the style of the original: pale blue "Tokimeki" and pink
"Memorial" with a blue edge, thin purple "Drama Series". The ribbon, the pink circles, (R) and the copyright
line are the movie's own pixels. All coordinates are movie pixels (288x200)."""
import math
import numpy as np
from PIL import Image, ImageDraw
W, H, S = 288, 200, 8                   # S: supersampling

def arc(cx, cy, rx, ry, a0, a1):
    n = max(6, int(abs(a1 - a0) / 6))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def bez(*p):
    out = []
    for i in range(17):
        t = i / 16; q = list(p)
        while len(q) > 1: q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out

# Letters as strokes: x to the right, y up, x-height 1, capitals 1.45. (advance width, strokes)
CAP = 1.45
GLYPHS = {
    'T': (1.05, [[(0, CAP), (1.05, CAP)], [(.525, CAP), (.525, 0)]]),
    'M': (1.25, [[(0, 0), (0, CAP), (.625, .45), (1.25, CAP), (1.25, 0)]]),
    'D': (.95, [[(0, 0), (0, CAP)] + bez((.35, CAP), (.95, CAP), (.95, .725)) + bez((.95, .725), (.95, 0), (.35, 0)) + [(0, 0)]]),
    'S': (.85, [bez((.82, 1.2), (.72, CAP), (.42, CAP)) + bez((.42, CAP), (.03, CAP), (.03, 1.1)) +
                bez((.03, 1.1), (.03, .82), (.43, .74)) + bez((.43, .74), (.85, .66), (.85, .37)) +
                bez((.85, .37), (.85, 0), (.42, 0)) + bez((.42, 0), (.1, 0), (0, .27))]),
    'o': (.9, [arc(.45, .5, .45, .5, 0, 360)]),
    'k': (.68, [[(0, CAP), (0, 0)], [(.64, 1), (0, .4)], [(.24, .62), (.68, 0)]]),
    'i': (0, [[(0, 1), (0, 0)], [(0, CAP), (0, CAP)]]),
    'l': (0, [[(0, CAP), (0, 0)]]),
    'm': (1.2, [[(0, 1), (0, 0)], arc(.3, .65, .3, .35, 180, 0) + [(.6, 0)], arc(.9, .65, .3, .35, 180, 0) + [(1.2, 0)]]),
    'e': (.9, [[(.02, .52), (.89, .52)] + arc(.45, .5, .44, .5, 3, 318)]),
    'r': (.45, [[(0, 1), (0, 0)], arc(.42, .55, .42, .43, 180, 85)]),
    'a': (.88, [arc(.44, .5, .44, .5, 0, 360), [(.88, 1), (.88, 0)]]),
    's': (.68, [bez((.64, .84), (.56, 1), (.33, 1)) + bez((.33, 1), (.03, 1), (.03, .76)) +
                bez((.03, .76), (.03, .57), (.34, .51)) + bez((.34, .51), (.68, .44), (.68, .25)) +
                bez((.68, .25), (.68, 0), (.34, 0)) + bez((.34, 0), (.08, 0), (0, .18))]),
    ' ': (.35, []),
}
SLANT = .2

def strokes(text, x, base, xh, gap):
    """Strokes of a line in movie pixels, and the x where it ends."""
    out = []
    for ch in text:
        adv, st = GLYPHS[ch]
        out += [[(x + (px + SLANT * py) * xh, base - py * xh) for px, py in s] for s in st]
        x += (adv + gap) * xh
    return out, x - gap * xh

def pen(lines, width):
    """Coverage (HxW, 0-1) of the strokes drawn with a round pen."""
    im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im); r = width * S / 2
    for s in lines:
        p = [(x * S, y * S) for x, y in s]
        if len(p) > 1: d.line(p, fill=255, width=max(1, round(2 * r)))
        for x, y in p: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255

def ramp(y0, y1, stops):
    y = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1)
    k = np.linspace(0, 1, len(stops)); c = np.array(stops, np.float32)
    return np.broadcast_to(np.stack([np.interp(y, k, c[:, i]) for i in range(3)], 1)[:, None], (H, W, 3))


# ---------------------------------------------------------------- the English lettering
EDGE = (92, 114, 186)
LINES = [   # text, x, baseline, x-height, letter gap, pen width, edge width, fill colours from top to bottom
    ('Tokimeki', 32, 66.5, 13.8, .5, 3.1, 1.35, [(176, 238, 250), (196, 232, 250), (236, 236, 252)]),
    ('Memorial', 31, 115, 22.6, .47, 5.0, 1.8, [(250, 146, 196), (248, 176, 214), (240, 222, 246)]),
    ('Drama Series', 93, 146.5, 12, .37, 2.5, 0, [(84, 56, 140), (84, 56, 140)]),
]

def lettering():
    """(alpha HxW, colour HxWx3 in 0-255) of the English lettering."""
    A = np.zeros((H, W), np.float32); C = np.zeros((H, W, 3), np.float32)      # C is premultiplied
    for text, x, base, xh, gap, w, edge, fill in LINES:
        st, end = strokes(text, x, base, xh, gap)
        inner = pen(st, w)[..., None]
        col = ramp(base - CAP * xh - w / 2, base + w / 2, fill)
        layers = ([(pen(st, w + 2 * edge)[..., None], np.array(EDGE, np.float32))] if edge else []) + [(inner, col)]
        for a, c in layers:
            C = C * (1 - a) + c * a; A = A * (1 - a[..., 0]) + a[..., 0]
    return A, C / np.maximum(A, 1e-6)[..., None]

# ---------------------------------------------------------------- compositing over the movie
def dilate(m, n=1):
    for _ in range(n):
        p = np.pad(m, 1)
        m = m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m

def blur(a, r):
    """Gaussian blur (sigma r) of an HxW array, zero outside."""
    n = int(3 * r); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * r * r)); k /= k.sum()
    a = np.apply_along_axis(np.convolve, 0, np.pad(a, ((n, n), (0, 0))), k, 'valid')
    return np.apply_along_axis(np.convolve, 1, np.pad(a, ((0, 0), (n, n))), k, 'valid')

def spread(a, known):
    """Fill the pixels of a (HxWxC) that are not known from the nearest known ones, softly."""
    out = a * known[..., None]; done = known.copy()
    for r in (1.0, 2.0, 4.0, 8.0, 20.0):
        w = blur(known.astype(float), r); v = np.dstack([blur(a[..., c] * known, r) for c in range(a.shape[2])])
        new = ~done & (w > .04)
        out[new] = v[new] / w[new][:, None]; done |= new
    return out

def box(x0, y0, x1, y1):
    m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True; return m

def japanese(ref):
    """Mask of the Japanese lettering (a little wider than its pixels) in the finished logo picture."""
    r, g, b = [ref[..., k] for k in range(3)]
    edge = (b - r > 40) & (g - r < 45) & (b - g > 25)                    # blue outlines, not the teal ribbon
    sub = (r + g + b < 520) & (box(88, 122, 246, 147) | box(200, 122, 250, 135))
    pink = (r - g > 30) & box(24, 76, 240, 104)                           # the fill of the big letters
    return dilate((edge | pink) & box(24, 32, 240, 135), 4) & ~box(239, 90, 260, 112) | dilate(sub, 2)

# The ribbon behind the lettering: x, upper and lower edge.
RIBBON = np.array([(24, 71.8, 72.2), (40, 65.4, 69.4), (58, 60.0, 65.8), (78, 58.4, 65.2), (103, 59.0, 65.8), (128, 61.6, 68.2),
                   (145, 64.2, 70.6), (162, 66.4, 72.4), (192, 67.8, 73.0), (222, 65.2, 69.4), (245, 61.0, 61.4)])

def smooth(x, xs, ys):
    """Catmull-Rom curve through (xs, ys)."""
    m = np.gradient(ys, xs); k = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    h = xs[k + 1] - xs[k]; t = (x - xs[k]) / h
    return ((2 * t**3 - 3 * t**2 + 1) * ys[k] + (t**3 - 2 * t**2 + t) * h * m[k] +
            (3 * t**2 - 2 * t**3) * ys[k + 1] + (t**3 - t**2) * h * m[k + 1])

CIRCLES = [(243.2, 131.3, 23.7), (216.3, 140.6, 16.3)]                  # the pink circles: centre and radius

def background(ref, hole):
    """The finished logo without lettering: paper and circles filled from around, the ribbon redrawn."""
    x = np.arange(W, dtype=float); on = (x >= RIBBON[0, 0]) & (x <= RIBBON[-1, 0])
    top, bot = [np.where(on, smooth(np.clip(x, 24, 245), RIBBON[:, 0], RIBBON[:, k]), 0) for k in (1, 2)]
    y = (np.arange(H * S) + .5)[:, None] / S
    cov = ((y >= top) & (y < bot) & on).reshape(H, S, W).mean(1).astype(np.float32)
    teal = (cov > .95) & ~hole                                           # its colour, column by column
    xs = [i for i in range(W) if teal[:, i].any()]
    col = np.array([np.median(ref[teal[:, i], i], 0) for i in xs])
    col = np.stack([np.interp(x, xs, col[:, k]) for k in range(3)], 1)[None]
    yy, xx = np.mgrid[0:H, 0:W] + .5
    disc = np.max([np.clip(r - np.hypot(xx - cx, yy - cy) + .5, 0, 1) for cx, cy, r in CIRCLES], 0)[..., None]
    pink = np.median(ref[(disc[..., 0] == 1) & ~hole], 0)
    plate = spread(ref, ~hole & ~dilate(cov > 0, 2) & ~box(196, 104, 272, 160) & ~box(236, 90, 254, 108))
    paper = plate.copy()
    plate = plate * (1 - disc) + pink * disc
    plate = plate * (1 - cov[..., None]) + col * cov[..., None]
    return np.where(hole[..., None], plate, ref), paper

def share(f, a, b, use):
    """How far f has moved from picture a to picture b around each pixel (0-1), measured on the pixels in use."""
    d = b - a
    num, den = ((f - a) * d).sum(2) * use, (d * d).sum(2) * use
    p = np.zeros((H, W)); done = np.zeros((H, W), bool)
    for r in (1.5, 3.0, 6.0, 14.0, 40.0):
        n, w = blur(num, r), blur(den, r); new = ~done & (w > 60)
        p[new] = n[new] / w[new]; done |= new
    return np.clip(p, 0, 1)

def sweeping(f, ref):
    """The dark ribbon that sweeps across the letters while they appear: teal, and not part of the finished logo."""
    r, g, b = [f[..., k] for k in range(3)]
    m = (g - r > 40) & (b - r > 40) & (r < 190) & (np.abs(f - ref).max(2) > 30) & box(0, 44, 288, 90)
    core = m & (blur(m.astype(float), 2.0) > .72)                        # the ribbon is a solid band; glow on edges is not
    for _ in range(4): core = dilate(core) & m
    return core | dilate(core) & (g - r > 14) & (b - r > 14)              # and its soft edge

def english(frames, ref):
    """{frame number: HxWx3 picture} with English lettering for {frame number: picture}; ref is the finished logo.

    Every frame is taken as a mix: finished logo x (1 - p) + passing effects x p, with p measured around each
    pixel on the Japanese lettering (1 = not drawn yet or faded out, in between under a petal or a glow).
    The effects are read from the pixels next to the lettering, and the English is laid down with the same p.
    The dark ribbon that sweeps across the letters while they appear stays in front."""
    hole = japanese(ref); plate, paper = background(ref, hole)
    paper = np.where((np.abs(plate - paper).max(2) > 12)[..., None] & box(20, 54, 272, 158)[..., None], paper, plate)
    A, C = lettering()
    out = {}
    for i, f in frames.items():
        sweep = sweeping(f, ref); near = dilate(sweep, 2)
        q = share(f, paper, plate, ~hole & ~near)[..., None]              # how much of ribbon and circles is there
        q[q > .9] = 1
        back = paper * (1 - q) + plate * q
        eff = back + spread(f - back, ~hole & ~near)                      # background plus the passing effects
        eff = np.where((hole | near)[..., None], eff, f).clip(0, 255)
        p = share(f, ref, eff, hole & ~near)
        p[p < .05] = 0; p[p > .9] = 1
        a = (A * (1 - p))[..., None]
        new = eff * (1 - a) + C * a
        out[i] = np.where(((hole | (A > 0)) & ~sweep)[..., None], new, f)
    return out
