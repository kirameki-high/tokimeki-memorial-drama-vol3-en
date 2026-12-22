"""Staff roll .PAK (ROLLA/ROLLB): N entries, each = u32 hdr0 (height-1 in low 10 bits), u32 hdr1 (width-1 in low 10 bits),
16 BGR555 palette words, XTRA chunk (16 bytes), PDAT chunk. PDAT rows: byte n, then a nibble stream; row length (n+2)*4.
Token = 8 bits (nibble aligned): op = top 2 bits, count = low 6 bits + 1.
op0 = end of row (rest 0), op1 = count literal nibbles, op2 = count pixels of 0, op3 = next nibble colour x count."""
import struct
import numpy as np

def entries(d):
    n = struct.unpack('>I', d[:4])[0]
    offs = struct.unpack('>%dI' % n, d[4:4 + 4 * n])
    base = 4 + 4 * n
    return [base + o for o in offs]

def parse(d, p):
    h0, h1 = struct.unpack('>II', d[p:p + 8])
    h = ((h0 >> 6) & 0x3ff) + 1; w = (h1 & 0x3ff) + 1
    pal = struct.unpack('>16H', d[p + 8:p + 40])
    q = p + 40
    chunks = {}
    while True:
        tag = d[q:q + 4]; ln = struct.unpack('>I', d[q + 4:q + 8])[0]
        if tag == b'PDAT':
            chunks['PDAT'] = (q, d[q + 8:q + 8 + ln]); break
        chunks[tag.decode()] = (q, d[q:q + ln]); q += ln
    return dict(h0=h0, h1=h1, w=w, h=h, pal=pal, chunks=chunks)

def decode(e):
    s = e['chunks']['PDAT'][1]; w, h = e['w'], e['h']
    img = np.zeros((h, w), np.uint8); i = 8; y = 0   # game starts 8 bytes into PDAT data (entry + 72)
    while y < h and i < len(s):
        n = s[i]; nxt = i + (n + 2) * 4
        nib = []
        for b in s[i + 1:nxt]: nib += [b >> 4, b & 15]
        k = 0; x = 0; row = img[y]
        while x < w and k + 1 < len(nib):
            t = (nib[k] << 4) | nib[k + 1]; k += 2
            op, c = t >> 6, (t & 63) + 1
            if op == 0: break
            if op == 1:
                for j in range(c):
                    if x < w and k < len(nib): row[x] = nib[k]
                    k += 1; x += 1
            elif op == 2: x += c
            else:
                col = nib[k]; k += 1
                row[x:x + c] = col; x += c
        i = nxt; y += 1
    return img, y, i

def to_rgb(img, pal):
    p = np.array(pal, np.uint32)
    lut = np.stack([(p & 31) << 3, ((p >> 5) & 31) << 3, ((p >> 10) & 31) << 3], 1).astype(np.uint8)
    return lut[img]
