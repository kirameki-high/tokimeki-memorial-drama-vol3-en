"""Longer player names (up to 8 Latin letters), first name entered before the surname: patch the SUBS1 (name entry) and DISPLAY (dialogue)
overlays inside NAUTS/PROG.DPK of a build image. SUBS1 grows, so PROG.DPK is rebuilt and moved to the
end of the data track (relocate.py), like GAMEn.DPK.

The SH-2 code is in this folder (subs1_names.s, disp_names.s, pencil.s); build.sh reassembles the .bin
files with sh4 binutils and the fonts come from mkfont.py; the dialogue-font width table is copied from the disc at apply time.
usage: apply_names.py IMAGE.bin"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import dpk, relocate, build_disc

BASE = 0x06038340          # load address of the overlays
CODE = 0x06043a00          # where subs1_names.bin is linked (just past SUBS1's end, 0x060439b0)
SYM = {}

# literal-pool words in SUBS1 that hold a routine address -> our wrapper
REDIRECT = {
    0x060399b0: ('my_insert', [0x0603a73c, 0x0603a948, 0x0603ae04]),
    0x06039a88: ('my_bs', [0x0603c8cc]),
    0x0603cde8: ('my_field', [0x06038f08, 0x0603a740, 0x0603a954, 0x0603ae08, 0x0603c4c8,
                              0x0603c5c8, 0x0603c8d4, 0x0603cbdc]),
    0x0603d374: ('my_d374', [0x06039838]),
    0x06039848: ('my_frame', [0x06039840]),
    0x06039890: ('my_glyph', [0x06039844]),
}
# First name first: the entry screen's first box edits the given name (struct+24) and the second the surname
# (struct+16). The game's code is the other way round, so each instruction that picks a field is swapped.
# address: (original, new)
ORDER = {
    0x060399e6: (0x7210, 0x7218), 0x06039a3c: (0x7218, 0x7210),      # insert a character, box 1 / box 2
    0x06039ac2: (0x7210, 0x7218), 0x06039b14: (0x7210, 0x7208),      # delete (box 2 adds 2 * cursor, 4-7)
    0x060396c0: (0x7214, 0x721c), 0x060396c4: (0x771c, 0x7714),      # name lengths [0x06043580] / [0x06043584]
    0x06039570: (0x7410, 0x7414), 0x06039572: (0x1214, 0x1215),      # the same lengths, read from an old struct
    0x06039578: (0x1235, 0x1234),
    0x06039792: (0x7cc8, 0x7ccc), 0x060397a4: (0x78cc, 0x78c8),      # confirm: length of surname / given name
}
for _a in (0x06038dfa, 0x0603a6fa, 0x0603a870, 0x0603adbe, 0x0603c46a, 0x0603c86e): ORDER[_a] = (0x7510, 0x7518)  # draw box 1
for _a in (0x06038e1a, 0x0603a716, 0x0603a886, 0x0603adda, 0x0603c57a, 0x0603c880): ORDER[_a] = (0x7518, 0x7510)  # draw box 2
ORDER_LIT = {0x0603963c: (0x06043584, 0x06043580)}
# OK on an empty box picks a random name: (start, first word there, end, literal, its value, our routine)
RANDOM = [(0x0603c3ee, 0xd530, 0x0603c456, 0x0603c4b0, 0x0603b5f8, 'my_rand0'),
          (0x0603c4fc, 0xd52c, 0x0603c566, 0x0603c5b0, 0x0603c038, 'my_rand1')]
PENCIL_AT = 0x0603c8ec
DISP_AT, DISP_SLOT = 0x0603b2c8, 0xb0

def rd(name): return open(os.path.join(HERE, name), 'rb').read()

def symbols():
    out = {}
    for l in open(os.path.join(HERE, 'subs1_names.sym')):
        a, _, n = l.split(); out[n] = int(a, 16)
    return out

def patch_subs1(d, kpr_widths):
    d = bytearray(d)
    assert len(d) == 0xb670 and BASE + len(d) <= CODE, 'unexpected SUBS1.BIN'
    sym = symbols()
    for orig, (name, lits) in REDIRECT.items():
        for a in lits:
            o = a - BASE
            assert struct.unpack('>I', d[o:o + 4])[0] == orig, hex(a)
            d[o:o + 4] = struct.pack('>I', sym[name])
    def swap(a, fmt, old, new):
        o = a - BASE; n = struct.calcsize(fmt)
        assert struct.unpack(fmt, d[o:o + n])[0] == old, hex(a)
        d[o:o + n] = struct.pack(fmt, new)
    for a, (old, new) in ORDER.items(): swap(a, '>H', old, new)
    for a, (old, new) in ORDER_LIT.items(): swap(a, '>I', old, new)
    for a, first, end, lit, old, name in RANDOM:
        swap(lit, '>I', old, sym[name])                # the mov.l lit,r5 at the start stays and loads our routine
        assert struct.unpack('>H', d[a - BASE:a - BASE + 2])[0] == first, hex(a)
        # jsr @r5 / nop / bra end / mov #0,r11 (the code at the end expects r11 = 0)
        d[a - BASE + 2:a - BASE + 10] = struct.pack('>4H', 0x450b, 0x0009, 0xa000 | (end - (a + 6) - 4) // 2, 0xeb00)
    p = rd('pencil.bin'); o = PENCIL_AT - BASE
    assert d[o:o + 2] == b'\xd7\x5a'
    d[o:o + len(p)] = p
    d += b'\0' * (CODE - BASE - len(d))
    code = bytearray(rd('subs1_names.bin')); k = sym['kprw'] - CODE
    assert code[k:k + 95] == bytes(95)
    code[k:k + 95] = kpr_widths
    return bytes(d + code)

def patch_display(d):
    d = bytearray(d); p = rd('disp_names.bin'); o = DISP_AT - BASE
    assert len(p) <= DISP_SLOT and d[o:o + 2] == b'\x2f\xe6'
    d[o:o + len(p)] = p
    return bytes(d)

def apply(img):
    _, fonts = dpk.read(build_disc.read_file(img, 'NAUTS/FONT.DPK'))
    mdb = dict(fonts)['KPRFONT.MDB']
    kpr_widths = bytes(mdb[8 + 4 * i] for i in range(95))    # ASCII 0x20-0x7E, as wrap.load_font
    header, files = dpk.read(build_disc.read_file(img, 'NAUTS/PROG.DPK'))
    out = []
    for name, data in files:
        if name == 'SUBS1.BIN': data = patch_subs1(data, kpr_widths)
        elif name == 'DISPLAY.BIN': data = patch_display(data)
        out.append((name, data))
    relocate.relocate(img, 'NAUTS/PROG.DPK', dpk.write(header, out))
    return 2

if __name__ == '__main__':
    apply(sys.argv[1])
