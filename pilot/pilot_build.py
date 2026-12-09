"""Pilot build: fills a copy of the translation sheet with the pilot scene's English, runs tools/build.py,
then applies per-clip voice overrides (clips that build.py would map to the same script line).
usage: pilot_build.py ORIG.bin OUT.bin"""
import sys, subprocess, struct
sys.path.insert(0, '/home/user/tm/scripts'); sys.path.insert(0, '/mnt/project-files/pilot')
from pilot_en import EN, CLIP_OVERRIDE
import iso, vox, cdsector, sz
P = '/mnt/project-files'
orig, out = sys.argv[1:3]
jp = {}
for l in open(P + '/output/script_lines.tsv', encoding='utf-8').read().split('\n')[1:]:
    r = l.split('\t')
    if len(r) > 6 and r[0] == '1' and r[1] == 'GAME05.SZ' and int(r[2]) in EN: jp[r[6]] = EN[int(r[2])]
lines = open(P + '/output/translation_sheet.tsv', encoding='utf-8').read().split('\n')
n = 0
for k in range(1, len(lines)):
    r = lines[k].split('\t')
    if len(r) > 2 and r[1] in jp:
        r[2] = jp[r[1]]; lines[k] = '\t'.join(r); n += 1
sheet = P + '/pilot/translation_sheet_pilot.tsv'
open(sheet, 'w', encoding='utf-8').write('\n'.join(lines))
print('sheet rows filled:', n, 'of', len(EN))
# voice sheet copy: each pilot clip's own subtitle text -> the English its head line carries
import re, reinsert, voicemap
T = {}
for l in open(P + '/output/glyph_table.tsv', encoding='utf-8').read().splitlines()[1:]:
    g, ch = l.split('\t')[:2]; T[int(g)] = ch
sbytes = open('/root/tm/data/d1/x/GAME1/GAME05.SZ', 'rb').read()
code, strings, _ = sz.parse(sbytes)
w2i = {(o + 1) // 2: i for i, o in enumerate(reinsert.offsets(strings)) if strings[i]}
vbase = {p: l for p, l, s in iso.files(orig)}['NAUTS/PN_VOX1.PAC']
ven = {}
with open(orig, 'rb') as fh:
    for cl in voicemap.clips(code):
        i = w2i.get(cl['lines'][0])
        if i not in EN: continue
        _, old = vox.parse(iso.sector(fh, vbase + cl['clip'], 1))
        vt = ' / '.join(vox.decode(e['text'], T) for e in old)
        ven[vt] = '||'.join(CLIP_OVERRIDE[cl['clip']]) if cl['clip'] in CLIP_OVERRIDE else EN[i]
vl = open(P + '/output/voice_sheet.tsv', encoding='utf-8').read().split('\n')
for k in range(1, len(vl)):
    r = vl[k].split('\t')
    if len(r) > 2 and r[1] in ven: r[2] = ven[r[1]]; vl[k] = '\t'.join(r)
vsheet = P + '/pilot/voice_sheet_pilot.tsv'
open(vsheet, 'w', encoding='utf-8').write('\n'.join(vl))
print('voice sheet rows filled:', sum(1 for l in vl[1:] if len(l.split('\t')) > 2 and l.split('\t')[2]), 'of', len(ven))
subprocess.run([sys.executable, P + '/tools/build.py', '--disc', '1', '--orig', orig, '--out', out, '--sheet', sheet, '--voice-sheet', vsheet], check=True)
CLIP_OVERRIDE = {}   # now carried by the voice sheet
ent = {p: (l, s) for p, l, s in iso.files(out)}
base = ent['NAUTS/PN_VOX1.PAC'][0]
for v, pages in CLIP_OVERRIDE.items():
    with open(orig, 'rb') as f: sec = iso.sector(f, base + v, 1)
    _, old = vox.parse(sec)
    assert len(old) == len(pages)
    new = vox.build(sec, [(o['start'], o['length'], o['speaker'], vox.encode_ascii(t)) for o, t in zip(old, pages)])
    cdsector.patch(out, (base + v) * 2048, new)
    print('override clip', hex(v), pages)
