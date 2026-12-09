"""Template-match KPRFONT glyphs against reference Japanese fonts to build a glyph->char table."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = sys.argv[1]
OUT = sys.argv[2]
F = open(FONT, 'rb').read()
BASE = 0x983
N = (len(F) - BASE) // 36


def glyph(i):
    bits = int.from_bytes(F[BASE + 36 * i:BASE + 36 * i + 36], 'big')
    return np.array([(bits >> (286 - 2 * p)) & 3 for p in range(144)], dtype=np.float32).reshape(12, 12) / 3.0


G = np.stack([glyph(i) for i in range(N)])

# candidate characters: all of JIS X 0208
cands = []
for h in list(range(0x21, 0x29))+list(range(0x30, 0x50)):
    for l in range(0x21, 0x7f):
        try:
            c = bytes([h | 0x80, l | 0x80]).decode('euc-jp')
            cands.append(c)
        except Exception:
            pass

fonts = [('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',0), ('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',1), ('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',0)]
refs = []
labels = []
for fp,idx in fonts:
    for size in (11, 12, 13):
        f = ImageFont.truetype(fp, size, index=idx)
        for ch in cands:
            im = Image.new('L', (16, 16), 0)
            ImageDraw.Draw(im).text((2, 2), ch, fill=255, font=f)
            a = np.asarray(im, dtype=np.float32) / 255.0
            for dy in (0, 1, 2, 3):
                for dx in (0, 1, 2, 3):
                    refs.append(a[dy:dy + 12, dx:dx + 12])
                    labels.append(ch)
R = np.stack(refs).reshape(len(refs), 144)
R = R - R.mean(1, keepdims=True)
R /= (np.linalg.norm(R, axis=1, keepdims=True) + 1e-6)
Gv = G.reshape(N, 144)
Gv = Gv - Gv.mean(1, keepdims=True)
Gv /= (np.linalg.norm(Gv, axis=1, keepdims=True) + 1e-6)

best = {}
for s in range(0, N, 64):
    S = Gv[s:s + 64] @ R.T
    for k in range(S.shape[0]):
        row = S[k]
        # best score per character
        order = np.argsort(-row)[:8000]
        seen = {}
        for j in order:
            ch = labels[j]
            if ch not in seen:
                seen[ch] = float(row[j])
            if len(seen) >= 30:
                break
        best[s + k] = list(seen.items())

with open(OUT, 'w', encoding='utf-8') as o:
    for i in range(N):
        b = best[i]
        o.write('%d\t%s\t%.3f\t%s\n' % (i, b[0][0], b[0][1], ' '.join('%s:%.3f' % x for x in b[1:])))
print(N, 'glyphs')
