"""Disc 2 build. Disc 2's script is identical to Disc 1, so it reuses current/translation_sheet.tsv
(written by build_all.py; run that first). Disc 2's voice clips are recorded differently (some join several lines),
so the voice sheet is current/voice_sheet.tsv plus every CLIP_EN entry from the batch modules
(Disc 2-only clip texts live in batch5/b5_disc2_clips.py). Clips with no row fall back to their script line's English.
usage: build_disc2.py ORIG2.bin OUT2.bin [--xdelta OUT.xdelta]"""
import sys, glob, subprocess, importlib.util
P = '/mnt/project-files'
def load(f):
    s = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
clip = {}
for f in sorted(glob.glob(P + '/batch[2-9]/b[2-9]_*.py')): clip.update(getattr(load(f), 'CLIP_EN', {}))
vl = open(P + '/current/voice_sheet.tsv', encoding='utf-8').read().split('\n')
have = {l.split('\t')[1] for l in vl[1:] if l.count('\t') >= 2}
ncol = len(vl[0].split('\t'))
add = [('\t'.join(['d2', k, v] + [''] * (ncol - 3))) for k, v in clip.items() if k not in have]
out = P + '/current/voice_sheet_d2.tsv'
open(out, 'w', encoding='utf-8').write('\n'.join(vl + add))
print('voice rows added for disc 2:', len(add))
cmd = [sys.executable, P + '/tools/build.py', '--disc', '2', '--orig', sys.argv[1], '--out', sys.argv[2],
       '--sheet', P + '/current/translation_sheet.tsv', '--voice-sheet', out] + sys.argv[3:]
subprocess.run(cmd, check=True)
# English proofreading articles: disc 2 has the same DATA.DPK and the same mini-game
XD = P + '/output/articles_en_xdt'
if glob.glob(XD + '/S06*.XDT'):
    sys.path.insert(0, P + '/tools')
    import articles_dpk
    print('articles: replaced %d XDTs; DATA.DPK relocated %s' % articles_dpk.apply_to_image(sys.argv[2], XD))
# English graphics: Konami credit, title subtitle, cast cards, name-entry tabs and the Latin letter page (tools/gfx_en.py)
sys.path.insert(0, P + '/tools'); import gfx_en
print('graphics replaced:', gfx_en.apply(sys.argv[2]))
