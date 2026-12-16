"""English date/place cards. Each scene that starts a day carries its date card as small 0x8030 pictures
(one per day, 72x22 with the place or 72x11 date only) in its XDT background file in DATA.DPK, listed in the
XDT header as records with ids 0x35xx (0x04xx for the October flashback cards). This redraws every card
in English on its own blue gradient and re-encodes it.

    python tools/datecards.py DATA_DIR OUT_DIR [PNG_DIR]

DATA_DIR holds the original XDTs (already translated XDTs in OUT_DIR are used instead and kept);
writes OUT_DIR/Sxxxx.XDT for every file in CARDS, and preview PNGs in PNG_DIR if given."""
import sys, os, struct, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import xdtimg, articles

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'LiberationSans-Bold.ttf')
if not os.path.exists(FONT): FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
SIZE = 10
PLACES = {'room': 'My Room', 'park': 'Central Park', 'home': 'After School', None: None}

# Every card, in header-record order: (month, day) and its place line (None = date only).
# Read off the decoded Japanese cards; the year is 1999 (October cards: 1997, a flashback).
def _days(m, ds): return [(m, d) for d in ds]
FEB = lambda *ds: _days(2, ds)
CARDS = {
    'S00E7.XDT': (None, _days(10, (1, 2, 3, 4, 6, 7, 8, 9))),
    'S00FF.XDT': ('room', FEB(*range(12, 29)) + [(3, 1)]),
    'S0180.XDT': (None, FEB(13, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27)),
    'S0191.XDT': (None, FEB(12, 13, 15, 17, 19, 20, 22, 26)),
    'S0223.XDT': ('park', FEB(13, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27)),
    'S0342.XDT': ('room', FEB(*range(12, 29)) + [(3, 1)]),
    'S0614.XDT': ('home', FEB(12, 13, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26)),
}
MON = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
WK = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

def records(x):
    """Card records in header order: (record offset, id, x, y, w, h, chunk index)."""
    t, ents = xdtimg.chunk_table(x)
    out = []
    for a in range(0x18, t - 27, 4):
        rid, typ, z, z2, rx, ry, rw, rh, ci, fl = struct.unpack('>IHHIHHHHII', x[a:a + 28])
        if (typ & 0x7fff) == 1 and z == 0 and z2 == 0 and 60 <= rw <= 110 and 9 <= rh <= 28 \
                and rx <= 20 and ry <= 10 and ci < len(ents) and x[ents[ci][0]:ents[ci][0] + 2] == b'\x80\x30':
            out.append((a, rid, rx, ry, rw, rh, ci))
    return out

def rgb(a):
    return np.dstack([a & 31, (a >> 5) & 31, (a >> 10) & 31]).astype(np.float32) * (255 / 31)

def to555(c):
    c = np.clip(np.rint(c * (31 / 255)), 0, 31).astype(np.uint16)
    return (c[..., 0] | (c[..., 1] << 5) | (c[..., 2] << 10) | 0x8000) & ~np.uint16(0x400)   # bit 10 is a codec flag

def text_mask(a):
    c = rgb(a)                                          # white glyphs: red channel well above the blue box's
    return (c[..., 0] > 140) & (a != 0)

def gradient(a):
    """The box colour: per column, the median of its plain (non-text) pixels; it only runs left to right."""
    c = rgb(a); h, w = a.shape
    m = (a != 0) & ~dilate(text_mask(a), 1) & (c[..., 2] > c[..., 0])   # skip the red Sunday glyph's edges
    xs, cols = [], []
    for x in range(w):
        ys = np.nonzero(m[:, x])[0]
        if len(ys): xs.append(x); cols.append(np.median(c[ys, x], 0))
    cols = np.array(cols)
    row = np.stack([np.interp(np.arange(w), xs, cols[:, k]) for k in range(3)], 1)
    k = 5; pad = np.pad(row, ((k, k), (0, 0)), mode='edge')   # smooth out leftover glyph edges
    row = np.stack([np.convolve(pad[:, ch], np.ones(2 * k + 1) / (2 * k + 1), 'valid') for ch in range(3)], 1)
    return np.broadcast_to(row, (h, w, 3))

def dilate(m, r):
    o = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o

def layer(w, h, items):
    """items: (x_center, y_top, text, rgb). Returns coverage (HxW) and colour (HxWx3)."""
    font = ImageFont.truetype(FONT, SIZE)
    cov = np.zeros((h, w), np.float32); col = np.zeros((h, w, 3), np.float32)
    for xc, y, parts in items:
        tw = sum(font.getlength(t) for t, _ in parts); x = xc - tw / 2
        for t, c in parts:
            im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((x, y), t, font=font, fill=255)
            k = np.asarray(im, np.float32) / 255
            col = np.where(k[..., None] > cov[..., None], np.array(c, np.float32), col)
            cov = np.maximum(cov, k); x += font.getlength(t)
    return cov, col

def width(t):
    return ImageFont.truetype(FONT, SIZE).getlength(t)

WHITE, RED = (248, 248, 248), (248, 64, 64)

def draw(a, month, day, place):
    """New card pixels (same size) for the Japanese card a."""
    h, w = a.shape
    box = a != 0
    cnt = box.sum(1)                                    # the date row spans the width, the place row less
    narrow = [y for y in range(6, h) if cnt[y] < 0.85 * cnt.max()]
    split = narrow[0] if place and narrow else h
    bg = gradient(a)
    year = 1997 if month == 10 else 1999
    wd = WK[datetime.date(year, month, day).weekday()]
    date = [(wd, RED if wd == 'Sun' else WHITE), (', %s %d' % (MON[month], day), WHITE)]
    top = (split - 10) // 2
    items = [(w / 2, top - 1, date)]
    newbox = box.copy()
    if place:
        en = PLACES[place]
        bw = min(w, max(int(box[split:].sum(1).max()), int(width(en)) + 8))
        x0 = (w - bw) // 2
        newbox[split:] = False; newbox[split:, x0:x0 + bw] = True
        newbox[split:] &= box[split:].any(1)[:, None]   # keep the original rows
        items.append((w / 2, split + (h - split - 10) // 2 - 1, [(en, WHITE)]))
    cov, col = layer(w, h, items)
    out = bg * (1 - cov[..., None]) + col * cov[..., None]
    px = to555(out)
    px = np.where(px & 0x7bff, px, 0x8001)              # pure black would read as transparent
    return np.where(newbox, px, 0).astype(np.uint16)

def preview(pix):
    return Image.fromarray(np.where((pix != 0)[..., None], rgb(pix), 0).astype(np.uint8))

def main(data_dir, out_dir, png_dir=None):
    os.makedirs(out_dir, exist_ok=True); n = 0
    for f, (place, dates) in CARDS.items():
        src = os.path.join(out_dir, f) if os.path.exists(os.path.join(out_dir, f)) else os.path.join(data_dir, f)
        if not os.path.exists(src): continue
        x = open(src, 'rb').read()
        recs = records(x)
        assert len(recs) == len(dates), (f, len(recs), len(dates))
        for k, ((a, rid, rx, ry, rw, rh, ci), (m, d)) in enumerate(zip(recs, dates)):
            t, ents = xdtimg.chunk_table(x)
            o = ents[ci][0]
            old, _ = xdtimg.decode(x, rw, rh, o + 8)
            new = draw(np.array(old, np.uint16).reshape(rh, rw), m, d, place)
            stream = xdtimg.encode([int(v) for v in new.ravel()], rw, rh)
            back, _ = xdtimg.decode(stream, rw, rh, 0)
            assert list(back) == [int(v) for v in new.ravel()], (f, k)
            x = articles.replace_chunk(x, o, stream); n += 1
            if png_dir:
                os.makedirs(png_dir, exist_ok=True)
                preview(new).resize((rw * 4, rh * 4), Image.NEAREST).save(os.path.join(png_dir, '%s_%02d.png' % (f[:5], k)))
        open(os.path.join(out_dir, f), 'wb').write(x)
    return n

if __name__ == '__main__':
    print('date cards drawn:', main(*sys.argv[1:4]))
