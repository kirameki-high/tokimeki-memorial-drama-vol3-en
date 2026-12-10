"""Longer player names (up to 8 Latin letters): patch the SUBS1 (name entry) and DISPLAY (dialogue)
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
