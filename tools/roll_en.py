"""English staff roll: draws translations/staff_roll.py into ROLLA.PAK / ROLLB.PAK (IMAGES.DPK) with the game's own row codec
(tools/rollpak.py). Every entry keeps its height, header words and XTRA chunk, so the scroll timing is unchanged.
usage: roll_en.py IMAGE.bin                      patch a build copy in place
       roll_en.py --preview DIR PAK_FOLDER        write PNG previews + PAKs from ROLLA.PAK / ROLLB.PAK only
Add --tl DIR to read staff_roll.py from another translations folder."""
import sys, os, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
import rollpak

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts') + '/'
BOLD = FD + 'LiberationSans-Bold.ttf'
REG = FD + 'LiberationSans-Regular.ttf'
TL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'translations')

def load_text(tl=None):
    path = os.path.join(tl or TL, 'staff_roll.py')
    spec = importlib.util.spec_from_file_location('staff_roll', path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m
W = 200
NAME_X, ROLE_X = 100, 5
STYLE = {  # kind: (font, px, y offset)
    'H': (BOLD, 11, 0), 'R': (REG, 10, 1), 'N': (BOLD, 12, 0), 'S': (REG, 9, 0), 'C': (BOLD, 12, 0),
    'T': (BOLD, 11, 0), 'L': (REG, 10, 1), 'name': (BOLD, 10, 1), 'small': (REG, 9, 1), 'P': (REG, 9, 0)}
# 16 greys, index = brightness (0 = transparent). Same white as the original (0x7bde).
PAL = [(round(i * 30 / 15)) * 0x421 for i in range(16)]

def glyphs(text, font, px, maxw):
    fo = ImageFont.truetype(font, px)
    l, t, r, b = fo.getbbox(text)
    g = Image.new('L', (r + 2, px + 6), 0)
    ImageDraw.Draw(g).text((0, 0), text, font=fo, fill=255)
    if g.width > maxw:  # squeeze horizontally rather than overflow the 200-px strip
        g = g.resize((maxw, g.height), Image.LANCZOS)
    return g

def put(canvas, g, x, y):
    x = int(round(x)); y = int(round(y))
    a = np.asarray(canvas); h, w = a.shape
    gg = np.asarray(g)[:max(0, h - y), :max(0, w - x)]
    a[y:y + gg.shape[0], x:x + gg.shape[1]] = np.maximum(a[y:y + gg.shape[0], x:x + gg.shape[1]], gg)

def draw_entry(items, h):
    a = np.zeros((h, W), np.uint8)
    for it in items:
        kind, y, text = it[:3]
        if kind == 'P':
            cx = it[3]; st = it[4] if len(it) > 4 else 'P'
            f, px, dy = STYLE[st]; g = glyphs(text, f, px, 96); put(a, g, cx - g.width / 2, y + dy); continue
        f, px, dy = STYLE[kind]
        if kind == 'R':
            for j, line in enumerate(text.split('\n')):
                put(a, glyphs(line, f, px, NAME_X - ROLE_X - 4), ROLE_X, y + dy + 11 * j)
        elif kind == 'N':
            put(a, glyphs(text, f, px, W - NAME_X - 2), NAME_X, y + dy)
        elif kind == 'S':
            g = glyphs(text, f, px, W - NAME_X); put(a, g, W - 3 - g.width, y + dy)
        elif kind == 'L':
            g = glyphs(text, f, px, NAME_X - 8); put(a, g, NAME_X - 6 - g.width, y + dy)
        elif kind == 'T':
            put(a, glyphs(text, f, px, W - 10), 6, y + dy)
        else:  # H, C centred
            g = glyphs(text, f, px, W - 4); put(a, g, (W - g.width) / 2, y + dy)
    return (a.astype(np.uint16) * 15 + 127) // 255   # 0..15 = palette index

# ---------------------------------------------------------------- encoder (inverse of rollpak.decode)
def encode_row(row):
    nib = []; x = 0; w = len(row)
    def tok(op, c): nib.extend([(op << 2) | ((c - 1) >> 4), (c - 1) & 15])
    last = w
    while last > 0 and row[last - 1] == 0: last -= 1
    while x < last:
        v = row[x]; run = 1
        while x + run < last and row[x + run] == v and run < 64: run += 1
        if v == 0:
            tok(2, run); x += run
        elif run >= 3:
            tok(3, run); nib.append(v); x += run
        else:  # literal span until a run of >=3 or a zero gap of >=2
            s = x; lit = []
            while x < last and len(lit) < 64:
                v = row[x]; r = 1
                while x + r < last and row[x + r] == v: r += 1
                if (v != 0 and r >= 3) or (v == 0 and r >= 2): break
                lit.append(v); x += 1
            if not lit: lit.append(row[x]); x += 1
            tok(1, len(lit)); nib.extend(lit)
    if x < w: tok(0, 1)
    if len(nib) % 2: nib.append(0)
    body = bytes((nib[i] << 4) | nib[i + 1] for i in range(0, len(nib), 2))
    n = max(0, -(-(1 + len(body)) // 4) - 2)
    out = bytes([n]) + body
    return out + b'\0' * ((n + 2) * 4 - len(out))

def encode(img):
    rows = b''.join(encode_row(list(r)) for r in img)
    return rows[:8] + rows          # the game starts reading 8 bytes into PDAT (entry + 72)

def build(orig, which, text):
    """orig: original PAK bytes. Returns the new PAK and the preview image."""
    E = text.entries(which)
    offs = rollpak.entries(orig); n = len(offs)
    body = b''; rel = []; previews = []
    for k, p in enumerate(offs):
        e = rollpak.parse(orig, p)
        img = draw_entry(E[k], e['h'])
        assert img.shape == (e['h'], W)
        pd = encode(img)
        xq, xtra = e['chunks']['XTRA']
        chunk = orig[p:p + 8] + struct.pack('>16H', *PAL) + xtra + b'PDAT' + struct.pack('>I', len(pd)) + pd
        rel.append(len(body)); body += chunk
        e2 = rollpak.parse(chunk, 0); dec, _, _ = rollpak.decode(e2)
        assert (dec == img).all(), 'round trip failed in entry %d' % k
        previews.append(rollpak.to_rgb(img, PAL))
    pak = struct.pack('>I', n) + struct.pack('>%dI' % n, *rel) + body
    return pak, np.concatenate(previews, 0)

def apply(img, tl=None):
    import dpkpatch
    from gfx_en import dpk_lba, dpk_get
    text = load_text(tl)
    done = []
    for which in ('ROLLA', 'ROLLB'):
        orig = dpk_get(img, 'IMAGES.DPK', which + '.PAK')
        if orig[:4] != b'\0\0\0\x12' or rollpak.parse(orig, rollpak.entries(orig)[0])['pal'][15] == PAL[15]:
            raise SystemExit('%s.PAK is not the original Japanese roll (already patched?)' % which)
        pak, _ = build(orig, which, text)
        spare = dpkpatch.replace(img, dpk_lba(img, 'IMAGES.DPK'), which + '.PAK', pak)
        done.append('%s.PAK %d->%d bytes (%d spare)' % (which, len(orig), len(pak), spare))
    return done

if __name__ == '__main__':
    args = sys.argv[1:]
    tl = None
    if '--tl' in args:
        k = args.index('--tl'); tl = args[k + 1]; del args[k:k + 2]
    if args[0] == '--preview':
        out, src = args[1], args[2]
        text = load_text(tl)
        os.makedirs(out, exist_ok=True)
        for which in ('ROLLA', 'ROLLB'):
            orig = open(os.path.join(src, which + '.PAK'), 'rb').read()
            pak, prev = build(orig, which, text)
            open(os.path.join(out, which + '_en.PAK'), 'wb').write(pak)
            Image.fromarray(prev).save(os.path.join(out, which + '_en.png'))
            print(which, len(orig), '->', len(pak))
    else:
        print(apply(args[0], tl))
