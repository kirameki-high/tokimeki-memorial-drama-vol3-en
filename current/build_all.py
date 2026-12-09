"""Disc 1 build with every translated batch: pilot + batch1 (GAME05) and every batchN/bN_*.py module (each names its FILE).
Each EN module names its FILE; CLIP_EN (optional) maps a clip's decoded subtitle text to English.
Writes current/translation_sheet.tsv and current/voice_sheet.tsv (copies), then runs tools/build.py.
usage: build_all.py ORIG.bin OUT.bin"""
import sys, subprocess, glob, importlib.util
sys.path.insert(0, '/home/user/tm/scripts'); sys.path.insert(0, '/mnt/project-files/pilot')
import sz, dpk, iso, reinsert, voicemap, vox
P = '/mnt/project-files'
def load(f):
    s = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
EN = {}   # file -> {idx: en}
CLIP_EN = {'はい。 / お。': 'Yes.||Oh.', 'ふ、ふわぁ…。': 'Wh-whoa...', 'えぐ…。': '*sniff*...'}
from pilot_en import EN as PEN
EN['GAME05.SZ'] = dict(PEN)
for f in sorted(glob.glob(P + '/batch1/b1_*.py')): EN['GAME05.SZ'].update(load(f).EN)
for f in sorted(glob.glob(P + '/batch[2-9]/b[2-9]_*.py') + glob.glob(P + '/batch[1-9][0-9]/b[1-9][0-9]_*.py')):
    m = load(f); EN.setdefault(m.FILE, {}).update(m.EN); CLIP_EN.update(getattr(m, 'CLIP_EN', {}))
orig, out = sys.argv[1:3]
jp, JPT = {}, {}
for l in open(P + '/output/script_lines.tsv', encoding='utf-8').read().split('\n')[1:]:
    r = l.split('\t')
    if len(r) > 6 and r[0] == '1': JPT[(r[1], int(r[2]))] = r[6]
    if len(r) > 6 and r[0] == '1' and r[1] in EN and int(r[2]) in EN[r[1]]: jp.setdefault(r[6], EN[r[1]][int(r[2])])
lines = open(P + '/output/translation_sheet.tsv', encoding='utf-8').read().split('\n')
for k in range(1, len(lines)):
    r = lines[k].split('\t')
    if len(r) > 2 and r[1] in jp: r[2] = jp[r[1]]; lines[k] = '\t'.join(r)
sheet = P + '/current/translation_sheet.tsv'
open(sheet, 'w', encoding='utf-8').write('\n'.join(lines))
T = {}
for l in open(P + '/output/glyph_table.tsv', encoding='utf-8').read().splitlines()[1:]:
    g, ch = l.split('\t')[:2]; T[int(g)] = ch
ent = {p: (l, s) for p, l, s in iso.files(orig)}
ven, nohead = {}, []
with open(orig, 'rb') as fh:
    l, s = ent['NAUTS/GAME1.DPK']; _, files = dpk.read(iso.sector(fh, l, (s + 2047) // 2048)[:s]); files = dict(files)
    vbase = ent['NAUTS/PN_VOX1.PAC'][0]
    for fn, en in EN.items():
        code, strings, _ = sz.parse(files[fn])
        w2i = {(o + 1) // 2: i for i, o in enumerate(reinsert.offsets(strings)) if strings[i]}
        for cl in voicemap.clips(code):
            i = w2i.get(cl['lines'][0])
            try: _, old = vox.parse(iso.sector(fh, vbase + cl['clip'], 1))
            except Exception: continue
            vt = ' / '.join(vox.decode(e['text'], T) for e in old)
            if vt in CLIP_EN: ven[vt] = CLIP_EN[vt]
            elif i in en: ven.setdefault(vt, en[i])
            elif JPT.get((fn, i)) in jp: ven.setdefault(vt, jp[JPT[(fn, i)]])  # line repeats text translated elsewhere
            else: nohead.append((fn, i))
vl = open(P + '/output/voice_sheet.tsv', encoding='utf-8').read().split('\n')
n = 0
for k in range(1, len(vl)):
    r = vl[k].split('\t')
    if len(r) > 2 and r[1] in ven: r[2] = ven[r[1]]; vl[k] = '\t'.join(r); n += 1
vsheet = P + '/current/voice_sheet.tsv'
open(vsheet, 'w', encoding='utf-8').write('\n'.join(vl))
print('lines with English:', {f: len(e) for f, e in EN.items()}, '| voice rows filled:', n, 'of', len(ven), '| clips without English:', len(nohead), nohead[:40])
subprocess.run([sys.executable, P + '/tools/build.py', '--disc', '1', '--orig', orig, '--out', out, '--sheet', sheet, '--voice-sheet', vsheet], check=True)
# English proofreading articles (tools/draw_articles.py -> output/articles_en_xdt): new DATA.DPK, relocated
XD = P + '/output/articles_en_xdt'
if glob.glob(XD + '/S06*.XDT'):
    sys.path.insert(0, P + '/tools')
    import articles_dpk
    print('articles: replaced %d XDTs; DATA.DPK relocated %s' % articles_dpk.apply_to_image(out, XD))
# English graphics: Konami credit, title subtitle, cast cards, name-entry tabs and the Latin letter page (tools/gfx_en.py)
sys.path.insert(0, P + '/tools'); import gfx_en
print('graphics replaced:', gfx_en.apply(out))
