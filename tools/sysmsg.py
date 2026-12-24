"""Backup-memory messages (memory full, erase all data, album data and so on).

The programs OPEN (title), MENU and ITP in NAUTS/PROG.DPK each carry the same block of messages, byte for byte
(only the pointers to the two device names differ), so translations/system.tsv lists each message once, with its offset inside the block.
They are drawn by the dialogue box: 3 lines, '|' is a line break. Japanese is in the voice-subtitle encoding
(see progtext.py), while Latin letters are single plain ASCII bytes, as the game's own 'RAM' and '(%d' are.
%s is the device name (the two rows 'Console' / 'Cartridge') and %d a number, filled in by the game's sprintf.
Messages are written in place, so the English must fit in max_bytes.

    python tools/sysmsg.py TRACK1.bin            # list the messages with their Japanese, from a disc
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gfx_en, progtext, wrap

BLOCKS = {'OPEN.BIN': 0xd134, 'MENU.BIN': 0x4900, 'ITP.BIN': 0x11fe4}
SIZE = 0x55c
POINTERS = [(0x2d8, 0x2e0), (0x558, 0x560)]      # device-name and yes/no pointer tables: never text
MAX_NAME, MAX_NUMBER = 'Cartridge', '99'          # widest values of %s and %d, for the line-width check


def read(d, i, T):
    """(Japanese text, bytes free for text) of the message at byte i: 2-byte codes and plain ASCII."""
    s, j = '', i
    while d[j]:
        if d[j] < 0x80: s += chr(d[j]); j += 1
        else: s += progtext.glyph(d[j], d[j + 1], T) or '?'; j += 2
    k = j
    while d[k] == 0: k += 1
    return s, k - i - 1


def check(en):
    """Why this English can't be used, or None."""
    if not all(0x20 <= ord(c) < 0x7f for c in en): return 'not plain ASCII'
    lines = en.replace('%s', MAX_NAME).replace('%d', MAX_NUMBER).split('|')
    if len(lines) > wrap.LINES: return 'more than %d lines' % wrap.LINES
    for k, l in enumerate(lines):
        if wrap.px(l) > wrap.OTHER: return 'line %d is too wide (%d > %d px)' % (k + 1, wrap.px(l), wrap.OTHER)
    return None


def rows(path):
    out = []
    for l in open(path, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        f = l.rstrip('\n').split('\t')
        out.append(dict(offset=int(f[0], 16), japanese=f[2], english=f[3] if len(f) > 3 else ''))
    return out


def formats(s): return [s[i:i + 2] for i in range(len(s)) if s[i] == '%']


def apply(img, tsv, T, log=print):
    """Write the English of tsv into the three programs of a disc image. Needs wrap.load_font first."""
    n = 0
    for name, base in BLOCKS.items():
        d = bytearray(gfx_en.dpk_get(img, progtext.DPK, name))
        for r in rows(tsv):
            en = r['english']
            if not en.strip(): continue
            i = base + r['offset']; jp, room = read(d, i, T)
            why = check(en)
            if jp != r['japanese']: why = 'Japanese differs on this disc'
            elif len(en) > room: why = 'too long (%d > %d bytes)' % (len(en), room)
            elif formats(en) != formats(jp): why = '%s / %d must be kept as in the Japanese'
            if why: log('  message %s@%x left in Japanese: %s' % (name, i, why)); continue
            d[i:i + room] = en.encode('ascii').ljust(room, b'\0'); n += 1
        gfx_en.dpk_put(img, progtext.DPK, name, bytes(d))
    return n


def messages(d, base, T):
    """(offset in block, max bytes, Japanese) of every message."""
    i = 0
    while i < SIZE:
        if d[base + i] == 0: i += 1; continue
        t = [b for a, b in POINTERS if a <= i < b]
        if t: i = t[0]; continue
        s, room = read(d, base + i, T); yield i, room, s
        i += room


if __name__ == '__main__':
    import build_disc
    T = build_disc.glyphs()
    for name, base in BLOCKS.items():
        for i, room, s in messages(gfx_en.dpk_get(sys.argv[1], progtext.DPK, name), base, T):
            print('%s\t%x\t%d\t%s' % (name, i, room, s))
