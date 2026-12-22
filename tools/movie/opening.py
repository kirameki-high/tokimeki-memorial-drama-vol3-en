"""The opening movie (TKOPEN.AVI) with the series logo in English.

process(data) returns the new file. The logo is on screen in frames 452-596; only those frames, and the few up to
the next keyframe (602), are encoded again with tm1.c, so the rest of the movie keeps its bytes. Every other frame
is a 15-byte "nothing changed" frame and stays one. Method and drawing: logo.py."""
import ctypes, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import avi, logo, tm
FIRST, LAST, REF = 452, 596, 574         # logo frames, and one where the finished logo stands still
W, H = tm.W, tm.H

def rgb(a):
    return np.stack([(a >> 10) & 31, (a >> 5) & 31, a & 31], -1).astype(float) * (255 / 31)

def pack(f):
    f = np.clip(np.rint(f * (31 / 255)), 0, 31).astype(np.uint16)
    return (f[..., 0] << 10) | (f[..., 1] << 5) | f[..., 2]

def blockmax(a, b):
    """The largest difference in any colour (0-31) between two pictures, for every 4x4 block."""
    d = np.abs(rgb(a & 0x7fff) - rgb(b & 0x7fff)) * (31 / 255)
    return np.rint(d).reshape(H // 4, 4, W // 4, 4, 3).max(axis=(1, 3, 4))

def load(data):
    """(chunks of the video frames, their bytes)"""
    v = [c for c in avi.chunks(data) if c[1] == b'00dc']
    return [data[c[2] + 8:c[2] + 8 + c[3]] for c in v], v

def process(data, lam=1.0, log=print):
    body, v = load(data)
    fr = np.zeros((H, W), np.uint16); raw, kind = {}, {}
    for i, c in enumerate(body):
        k = tm.decode(c, fr)[0] if c else 'empty'
        if i >= FIRST - 1: raw[i], kind[i] = fr.copy(), k
        if i > LAST and k == 'key': stop = i; break
    pics = {i: rgb(raw[i] & 0x7fff) for i in range(FIRST, LAST + 1) if kind[i] in ('key', 'inter')}
    new = logo.english(pics, rgb(raw[REF] & 0x7fff))
    out = ctypes.create_string_buffer(400000); chunks = {}; rec = raw[FIRST - 1]
    last, tries = None, np.zeros((H // 4, W // 4), int)
    for i in range(FIRST, stop):
        if kind[i] not in ('key', 'inter'): continue                     # repeats the picture before it
        key = kind[i] == 'key'
        want = pack(new[i]) if i in new else raw[i] & 0x7fff
        prev = np.zeros_like(rec) if key else rec
        # keep a block that is within 1 of 31 levels, or that stands still and has been drawn three times already
        still = blockmax(last, want) <= 1 if last is not None and not key else np.zeros((H // 4, W // 4), bool)
        tries[~still] = 0; last = want
        skip = ((blockmax(prev, want) <= 1) | (tries >= 3)).astype(np.uint8).ravel()
        want = np.ascontiguousarray(want)
        while True:
            work = prev.copy()
            n = tm.L.tm1_encode(want.ctypes.data, work.ctypes.data, skip.ctypes.data, int(key), lam, out, 400000)
            if n != -3: break
            # a kept block left the running differences where no code reaches: draw its neighbours too
            b = tm.L.tm1_fail_block(); near = [k for k in (b - 1, b - W // 4, b - 2, b - W // 4 - 1, b - W // 4 + 1) if k >= 0 and skip[k]]
            assert near, (i, divmod(b, W // 4))
            skip[near[0]] = 0
        assert n > 0, (i, n)
        chk = prev.copy()
        assert tm.L.tm1_decode(out, n, int(key), chk.ctypes.data) >= 0 and np.array_equal(chk, work), i
        rec = work; tries += skip.reshape(tries.shape) == 0; hb = list(tm.hdr(body[i])[1]); hb[0] = 8             # compression 8, the kind tm1.c writes
        chunks[i] = tm.scramble(body[i][0], hb, out.raw[0]) + out.raw[:n]
    log('    opening movie: %d frames drawn, %d encoded' % (len(new), len(chunks)))
    return rebuild(data, v, chunks)

def rebuild(d, v, chunks):
    """The AVI with some video chunks replaced, and its index pointing at the new places."""
    at = {c[2]: i for i, c in enumerate(v)}
    def copy(p, end):
        o = bytearray()
        while p + 8 <= end:
            tag, ln = d[p:p + 4], struct.unpack('<I', d[p + 4:p + 8])[0]
            if tag in (b'RIFF', b'LIST'): b = d[p + 8:p + 12] + copy(p + 12, p + 8 + ln)
            elif at.get(p) in chunks: b = chunks[at[p]]
            else: b = d[p + 8:p + 8 + ln]
            o += tag + struct.pack('<I', len(b)) + b + b'\0' * (len(b) & 1)
            p += 8 + ln + (ln & 1)
        return bytes(o)
    new = bytearray(copy(0, len(d)))
    old, now = avi.chunks(d), avi.chunks(bytes(new))
    oi, ni = [next(c for c in cs if c[1] == b'idx1') for cs in (old, now)]
    om, nm = [next(c for c in cs if c[1] == b'LISTmovi')[2] + 8 for cs in (old, now)]
    where = {o[2] - om: (n[2] - nm, n[3]) for o, n in zip(old, now)}     # same chunks in the same order
    for k in range(oi[3] // 16):
        tag, fl, off, ln = struct.unpack('<4sIII', d[oi[2] + 8 + 16 * k:oi[2] + 24 + 16 * k])
        struct.pack_into('<II', new, ni[2] + 16 + 16 * k, *where[off])
    return bytes(new)

if __name__ == '__main__':
    data = open(sys.argv[1], 'rb').read(); new = process(data)
    open(sys.argv[2], 'wb').write(new); print(len(data), '->', len(new), 'bytes')
