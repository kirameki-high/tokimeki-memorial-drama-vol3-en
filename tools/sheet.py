"""Review sheet: game glyph next to the current guess. Usage: sheet.py font table.tsv out.png start count"""
import sys
from PIL import Image, ImageDraw, ImageFont
F = open(sys.argv[1], 'rb').read()
rows = [l.rstrip('\n').split('\t') for l in open(sys.argv[2], encoding='utf-8')]
order = sorted([r for r in rows if int(r[0]) >= 169 and int(r[2]) > 0], key=lambda r: -int(r[2]))
start, count = int(sys.argv[4]), int(sys.argv[5])
sel = order[start:start + count]
jf = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 34)
sf = ImageFont.truetype('/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', 12)
cols = 10
CW, CH = 100, 58
im = Image.new('L', (cols * CW, ((len(sel) + cols - 1) // cols) * CH), 255)
dr = ImageDraw.Draw(im)
pal = [255, 170, 85, 0]
for k, r in enumerate(sel):
    g = int(r[0])
    x0, y0 = (k % cols) * CW, (k // cols) * CH
    bits = int.from_bytes(F[0x983 + 36 * g:0x983 + 36 * g + 36], 'big')
    for p in range(144):
        v = pal[(bits >> (286 - 2 * p)) & 3]
        dr.rectangle([x0 + 4 + (p % 12) * 3, y0 + 4 + (p // 12) * 3, x0 + 6 + (p % 12) * 3, y0 + 6 + (p // 12) * 3], fill=v)
    dr.text((x0 + 48, y0 + 4), r[1], font=jf, fill=0)
    dr.text((x0 + 4, y0 + 42), '%d' % k, font=sf, fill=0)
    dr.line([x0 + CW - 1, y0, x0 + CW - 1, y0 + CH], fill=180)
    dr.line([x0, y0 + CH - 1, x0 + CW, y0 + CH - 1], fill=180)
im.save(sys.argv[3])
print(' '.join('%d:%s' % (k, r[1]) for k, r in enumerate(sel)))
