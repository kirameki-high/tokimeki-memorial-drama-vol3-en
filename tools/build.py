"""One-step build: translation sheet -> patched disc image.

usage: build.py --disc 1 --orig ORIG.bin --out OUT.bin [--sheet script_unique.tsv] [--dump script_dump.tsv]
                [--tabs nametabs.tsv] [--xdelta OUT.xdelta]
- English comes from the 'english' column of the sheet, matched by Japanese text, so one translation
  covers every place (and both discs) where that line appears.
- The original image is only read; OUT is a new file."""
import argparse, os, shutil, subprocess, sys, collections
sys.path.insert(0, '/home/user/tm/scripts')
import re, sz, dpk, iso, reinsert, relocate, nametabs, vox, cdsector, voicemap

P = '/mnt/project-files'
ap = argparse.ArgumentParser()
ap.add_argument('--disc', required=True)
ap.add_argument('--orig', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--sheet', default=P + '/output/translation_sheet.tsv')
ap.add_argument('--lines', default=P + '/output/script_lines.tsv')
ap.add_argument('--tabs', default=P + '/tools/nametabs.tsv')
ap.add_argument('--voice-sheet', default=P + '/output/voice_sheet.tsv')
ap.add_argument('--xdelta')
a = ap.parse_args()
assert os.path.abspath(a.orig) != os.path.abspath(a.out)

def rows(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l]

english = {r['japanese']: r['english'] for r in rows(a.sheet) if r.get('english', '').strip()}
voice_en = {r['voice_text']: r['english'] for r in rows(a.voice_sheet) if r.get('english', '').strip()} if os.path.exists(a.voice_sheet) else {}
GLY = {}
for l in open(P + '/output/glyph_table.tsv', encoding='utf-8').read().splitlines()[1:]:
    g, ch = l.split('\t')[:2]; GLY[int(g)] = ch
all_lines = collections.defaultdict(dict)       # file -> {line index: japanese} for this disc
for r in rows(a.lines):
    if r['disc'] == a.disc: all_lines[r['file']][int(r['index'])] = r['japanese']
where = collections.defaultdict(dict)          # file -> {line index: english}
for r in rows(a.lines):
    if r['disc'] == a.disc and r['japanese'] in english:
        where[r['file']][int(r['index'])] = english[r['japanese']]

dpkname = 'NAUTS/GAME%s.DPK' % a.disc
entry = {p: (l, s) for p, l, s in iso.files(a.orig)}[dpkname]
with open(a.orig, 'rb') as f:
    raw = iso.sector(f, entry[0], (entry[1] + 2047) // 2048)[:entry[1]]
header, files = dpk.read(raw)

out_files, report = [], []
voice_jobs = {}                                 # clip sector offset in PN_VOXn.PAC -> english
tabs = {}
for l in open(a.tabs, encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    r = l.rstrip('\n').split('\t'); tabs[int(r[0])] = r[2:]
for name, data in files:
    if name.endswith('.SZ') and name in where:
        E = where[name]
        code, strings, _ = sz.parse(data)
        w2i = {(o + 1) // 2: i for i, o in enumerate(reinsert.offsets(strings)) if strings[i]}
        for cl in voicemap.clips(code):
            idx = [w2i.get(w) for w in cl['lines']]
            fallback = [E.get(k) for k in idx]
            # voice_sheet English wins (looked up by the clip's own text later); else head + continuation lines
            voice_jobs.setdefault(cl['clip'], ' '.join(x for x in fallback if x) if all(fallback) else None)
        data, rep = reinsert.rebuild(data, E)
        report.append((name, len(E), rep))
    elif name.endswith('.SZ'):
        code, strings, _ = sz.parse(data)
        for cl in voicemap.clips(code): voice_jobs.setdefault(cl['clip'], None)
    if name.startswith('NAMEID') or name.startswith('CHNGID'):
        col = 0 if name.startswith('NAMEID') else 1
        names = {t: (v[col] if len(v) > col and v[col] else v[0]) for t, v in tabs.items()}
        data = nametabs.build_bytes(data, names)
    out_files.append((name, data))

print('Disc', a.disc, '- lines with English:', sum(len(v) for v in where.values()))
for name, n, rep in report:
    flag = ''
    if rep.get('over_cap'): flag += '  OVER SIZE CAP by %d bytes' % rep['over_cap']
    if rep['too_long_pinned']: flag += '  %d fixed-position lines too long (left in Japanese)' % len(rep['too_long_pinned'])
    print('%-10s %4d lines  %6d -> %6d bytes%s' % (name, n, rep['size'][0], rep['size'][1], flag))
shutil.copyfile(a.orig, a.out)
print('relocated', dpkname, relocate.relocate(a.out, dpkname, dpk.write(header, out_files)))
vox_entry = {p: (l, s) for p, l, s in iso.files(a.out)}['NAUTS/PN_VOX%s.PAC' % a.disc]
bad = []
with open(a.out, 'rb') as f:
    secs = {v: iso.sector(f, vox_entry[0] + v, 1) for v in voice_jobs}
done = 0
for v, en in sorted(voice_jobs.items()):
    try:
        _, old = vox.parse(secs[v])
        vt = ' / '.join(vox.decode(e['text'], GLY) for e in old)
        en = voice_en.get(vt, en)
        if not en: continue
        if not vt.strip() or old[-1]['start'] + old[-1]['length'] <= old[0]['start']:
            continue  # clip shows no subtitle in the original (e.g. a sniffle): leave it as it is
        new = vox.build(secs[v], vox.english_entries(old, reinsert.ALIASES_APPLY(en)))
        cdsector.patch(a.out, (vox_entry[0] + v) * 2048, new); done += 1
    except Exception as e:
        if en: bad.append((hex(v), str(e)))
print('voice clips with English subtitles:', done, 'failed:', len(bad), bad[:10])
if a.xdelta:
    subprocess.run(['xdelta3', '-e', '-f', '-s', a.orig, a.out, a.xdelta], check=True)
    print('patch', a.xdelta, os.path.getsize(a.xdelta), 'bytes')
