"""Batch 1 build: all of GAME05.SZ (Disc 1). Merges pilot/pilot_en.py and batch1/b1_*.py,
writes batch1/translation_sheet_b1.tsv and batch1/voice_sheet_b1.tsv (copies; the masters are untouched),
then runs tools/build.py.  usage: batch1_build.py ORIG.bin OUT.bin
Voiced English: each clip gets its head line's English, which carries the whole speech (follow-on lines included),
unless CLIP_EN below gives that clip's subtitle text its own English ('||' = page break)."""
import sys, subprocess, glob, importlib.util, collections
sys.path.insert(0, '/home/user/tm/scripts'); sys.path.insert(0, '/mnt/project-files/pilot')
import sz, dpk, iso, reinsert, voicemap, vox
from pilot_en import EN as PEN
P = '/mnt/project-files'
EN = dict(PEN)
for f in sorted(glob.glob(P + '/batch1/b1_*.py')):
    s = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); EN.update(m.EN)
# clips whose subtitle differs from what their script line's English says
CLIP_EN = {
    'はい。 / お。': 'Yes.||Oh.',
    'ふ、ふわぁ…。': 'Wh-whoa...',
    'えぐ…。': '*sniff*...',
}
orig, out = sys.argv[1:3]
jp = {}
for l in open(P + '/output/script_lines.tsv', encoding='utf-8').read().split('\n')[1:]:
    r = l.split('\t')
    if len(r) > 6 and r[0] == '1' and r[1] == 'GAME05.SZ' and int(r[2]) in EN: jp.setdefault(r[6], EN[int(r[2])])
lines = open(P + '/output/translation_sheet.tsv', encoding='utf-8').read().split('\n')
for k in range(1, len(lines)):
    r = lines[k].split('\t')
    if len(r) > 2 and r[1] in jp: r[2] = jp[r[1]]; lines[k] = '\t'.join(r)
sheet = P + '/batch1/translation_sheet_b1.tsv'
open(sheet, 'w', encoding='utf-8').write('\n'.join(lines))
T = {}
for l in open(P + '/output/glyph_table.tsv', encoding='utf-8').read().splitlines()[1:]:
    g, ch = l.split('\t')[:2]; T[int(g)] = ch
ent = {p: (l, s) for p, l, s in iso.files(orig)}
with open(orig, 'rb') as fh:
    l, s = ent['NAUTS/GAME1.DPK']; _, files = dpk.read(iso.sector(fh, l, (s + 2047) // 2048)[:s])
    code, strings, _ = sz.parse(dict(files)['GAME05.SZ'])
    w2i = {(o + 1) // 2: i for i, o in enumerate(reinsert.offsets(strings)) if strings[i]}
    vbase = ent['NAUTS/PN_VOX1.PAC'][0]
    ven, nohead = {}, []
    for cl in voicemap.clips(code):
        i = w2i.get(cl['lines'][0])
        try: _, old = vox.parse(iso.sector(fh, vbase + cl['clip'], 1))
        except Exception: continue
        vt = ' / '.join(vox.decode(e['text'], T) for e in old)
        if vt in CLIP_EN: ven[vt] = CLIP_EN[vt]
        elif i in EN: ven.setdefault(vt, EN[i])
        else: nohead.append((i, vt))
vl = open(P + '/output/voice_sheet.tsv', encoding='utf-8').read().split('\n')
n = 0
for k in range(1, len(vl)):
    r = vl[k].split('\t')
    if len(r) > 2 and r[1] in ven: r[2] = ven[r[1]]; vl[k] = '\t'.join(r); n += 1
vsheet = P + '/batch1/voice_sheet_b1.tsv'
open(vsheet, 'w', encoding='utf-8').write('\n'.join(vl))
print('lines with English:', len(EN), '| voice rows filled:', n, 'of', len(ven), '| clips without English:', nohead)
subprocess.run([sys.executable, P + '/tools/build.py', '--disc', '1', '--orig', orig, '--out', out, '--sheet', sheet, '--voice-sheet', vsheet], check=True)
