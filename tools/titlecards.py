"""The full-screen title cards in English (single-picture scene files in DATA.DPK, same on both discs):
S0139 is the black card that opens a new game (1999年　冬 -> Winter, 1999) and S0673 the white closing card
(終 -> The End). The build writes them next to the articles and date cards (step 4 of build_disc.py).

    python tools/titlecards.py DATA_DIR OUT_DIR [PNG_DIR]"""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import articles, xdtimg
from gfx_en import SERIF, SERIF_BI

W, H = 288, 144
# file: (md5 of the original, text, font, size, centre x, centre y). The colours come from the card itself.
CARDS = {
    'S0139.XDT': ('2a435d6a08f57b1f35d5a7bc2c4d445b', 'Winter, 1999', SERIF, 27, 144, 65),
    'S0673.XDT': ('a7a68d314b4efe9c5f1fa716a877564d', 'The End', SERIF_BI, 24, 236, 120),
}
LEVELS = 6                              # shades between ink and paper: few, so that the picture stays small

def render(text, font, size, cx, cy):
    S = 4; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(font, size * S)
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    d.text((cx * S - (x0 + x1) / 2, cy * S - (y0 + y1) / 2), text, font=f, fill=255)
    a = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
    return np.round(a * LEVELS) / LEVELS

def split(a):
    return np.dstack([a & 31, (a >> 5) & 31, (a >> 10) & 31]).astype(np.float32)

def redraw(x, spec):
    """(new XDT bytes, picture) for one card."""
    _, text, font, size, cx, cy = spec
    _, ents = xdtimg.chunk_table(x); off = ents[0][0]
    px, _ = xdtimg.decode(x, W, H, off + 8)
    a = np.array(px, np.uint16)
    vals, n = np.unique(a, return_counts=True)
    paper = vals[n.argmax()]
    dist = np.abs(split(vals.reshape(1, -1)) - split(np.array([[paper]], np.uint16))).sum(2)[0]
    ink = vals[dist.argmax()]           # the lettering's solid colour: the one furthest from the background
    k = render(text, font, size, cx, cy)[..., None]
    c = np.rint(split(np.array([[paper]], np.uint16)) * (1 - k) + split(np.array([[ink]], np.uint16)) * k).astype(np.uint16)
    new = (c[..., 0] | (c[..., 1] << 5) | (c[..., 2] << 10) | 0x8000) & ~np.uint16(0x400)   # bit 10 is a codec flag
    new = np.where(k[..., 0] == 0, paper, new)
    pix = [int(v) for v in new.ravel()]
    stream = xdtimg.encode(pix, W, H)
    assert list(xdtimg.decode(stream, W, H, 0)[0]) == pix, text
    return articles.replace_chunk(x, off, stream), Image.fromarray((split(new) * (255 / 31)).astype(np.uint8))

def main(data_dir, out_dir, png_dir=None):
    os.makedirs(out_dir, exist_ok=True); n = 0
    for f, spec in CARDS.items():
        x = open(os.path.join(data_dir, f), 'rb').read()
        if hashlib.md5(x).hexdigest() != spec[0]:
            print('  %s differs from the version this card was drawn for: left as it is' % f); continue
        new, im = redraw(x, spec)
        open(os.path.join(out_dir, f), 'wb').write(new); n += 1
        if png_dir: os.makedirs(png_dir, exist_ok=True); im.save(os.path.join(png_dir, f[:5] + '.png'))
    return n

if __name__ == '__main__':
    print('title cards drawn:', main(*sys.argv[1:4]))
