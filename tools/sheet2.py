"""Re-extract the script from the string tables (exact line boundaries) with speaker and kind.
Writes output/script_lines.tsv (every line, every file, both discs) and output/translation_sheet.tsv
(one row per unique Japanese line, with an empty english column). Never overwrites a sheet that has English."""
import sys, re, glob, collections, os
sys.path.insert(0, '/home/user/tm/scripts')
import sz, reinsert, voicemap, vox, iso
IMG = {'1': '/root/tm/disc/orig_t1.bin', '2': '/root/tm/disc/orig_t2disc2.bin'}
VOX = {}
BADCLIP = []
CLIPS = []
def clip_text(disc, v):
    if disc not in VOX:
        if not os.path.exists(IMG[disc]): VOX[disc] = None
        else:
            fh = open(IMG[disc], 'rb'); lba = {p: l for p, l, _ in iso.files(IMG[disc])}['NAUTS/PN_VOX%s.PAC' % disc]; VOX[disc] = (fh, lba)
    if VOX[disc] is None: return ''
    fh, lba = VOX[disc]
    try: _, E = vox.parse(iso.sector(fh, lba + v, 1))
    except Exception as e: BADCLIP.append((disc, hex(v), str(e))); return '?'
    return ' / '.join(vox.decode(e['text'], T) for e in E)
from textcodec import decode_at
P = '/mnt/project-files'
T = {}
for l in open(P + '/output/glyph_table.tsv', encoding='utf-8').read().splitlines()[1:]:
    g, ch = l.split('\t')[:2]; T[int(g)] = ch
TABS = {}
for l in open(P + '/tools/nametabs.tsv', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    r = l.rstrip('\n').split('\t'); TABS[int(r[0]) + 1] = r[2]

def dec(x):
    o, j = '', 0
    while j < len(x):
        r = decode_at(x, j)
        if r is None: o += '{%02x}' % x[j]; j += 1; continue
        o += T[r[1]] if r[0] == 'g' else r[1]; j += r[2]
    return o

def japanese(x):
    return bool(x)   # leading half-width chars (e.g. "10年") are fine; non-text is filtered by the kana/kanji check below

lines = []
for disc, pat in (('1', '/root/tm/data/d1/x/GAME1/GAME*.SZ'), ('2', '/root/tm/data/d2/x/GAME2/GAME*.SZ')):
    for f in sorted(glob.glob(pat)):
        d = open(f, 'rb').read(); code, strings, trailer = sz.parse(d)
        offs = reinsert.offsets(strings)
        spk = collections.defaultdict(set)
        for m in re.finditer(rb'\xc0[\x6a\x6b\x6e]\xe3(..)(..)', code, re.S):
            spk[int.from_bytes(m.group(2), 'big')].add(int.from_bytes(m.group(1), 'big'))
        voice = {}                      # line index -> ('head', clip, [continuation idx]) or ('cont', head idx)
        w2i = {(o + 1) // 2: k for k, o in enumerate(offs) if strings[k]}
        for cl in voicemap.clips(code):
            idx = [w2i.get(w) for w in cl['lines']]
            if idx[0] is None: continue
            voice.setdefault(idx[0], ('head', [], idx[1:]))[1].append(cl['clip'])
            for k in idx[1:]:
                if k is not None: voice[k] = ('cont', idx[0])
        for i, x in enumerate(strings):
            if not japanese(x): continue
            w = (offs[i] + 1) // 2
            kind = 'dialogue' if w in spk else 'fixed'
            who = ','.join(TABS.get(s, 'speaker %d' % s) for s in sorted(spk.get(w, ())))
            text = dec(x)
            if not re.search(r'[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff00-\uffef…]', text): continue  # voice ids, labels
            vt, vnote = '', ''
            if i in voice and voice[i][0] == 'head':
                vt = ' + '.join(clip_text(disc, v) for v in voice[i][1])
                for v in voice[i][1]:
                    CLIPS.append((disc, f.rsplit('/', 1)[1], v, who, clip_text(disc, v), text,
                                  [dec(strings[k]) for k in voice[i][2] if k is not None]))
                if voice[i][2]: vnote = 'clip also speaks the next %d line(s)' % len(voice[i][2])
            elif i in voice:
                vnote = 'spoken inside the clip of: ' + dec(strings[voice[i][1]])
            lines.append((disc, f.rsplit('/', 1)[1], i, kind, who, len(x), text, vt, vnote))

with open(P + '/output/script_lines.tsv', 'w', encoding='utf-8') as o:
    o.write('disc\tfile\tindex\tkind\tspeaker\tbytes\tjapanese\tvoice_text\tvoice_note\n')
    for r in lines: o.write('\t'.join(map(str, r)) + '\n')

uniq = collections.OrderedDict()
for disc, f, i, kind, who, nb, jp, vt, vnote in lines:
    u = uniq.setdefault(jp, {'n': 0, 'kind': set(), 'who': set(), 'min': nb, 'first': '%s/%s#%d' % (disc, f, i), 'vt': '', 'vnote': ''})
    u['vt'] = u['vt'] or vt; u['vnote'] = u['vnote'] or vnote
    u['n'] += 1; u['kind'].add(kind); u['min'] = min(u['min'], nb)
    if who: u['who'].update(who.split(','))
out = P + '/output/translation_sheet.tsv'
if os.path.exists(out) and any(l.split('\t')[2].strip() for l in open(out, encoding='utf-8').read().split('\n')[1:] if l.count('\t') >= 2):
    sys.exit('translation_sheet.tsv already has English; not overwriting')
with open(out, 'w', encoding='utf-8') as o:
    o.write('id\tjapanese\tenglish\tspeaker\tkind\tmax_bytes\toccurrences\tfirst_seen\tvoice_text\tvoice_note\n')
    for k, (jp, u) in enumerate(uniq.items(), 1):
        kind = 'fixed' if 'fixed' in u['kind'] else 'dialogue'
        mx = str(u['min']) if kind == 'fixed' else ''
        o.write('%d\t%s\t\t%s\t%s\t%s\t%d\t%s\t%s\t%s\n' % (k, jp, ','.join(sorted(u['who'])), kind, mx, u['n'], u['first'], u['vt'], u['vnote']))
print(len(lines), 'lines,', len(uniq), 'unique; unreadable clips:', len(BADCLIP), BADCLIP[:5])

# voice_sheet.tsv: one row per unique voice-clip subtitle text (what voiced lines actually show)
vs = collections.OrderedDict()
for disc, f, v, who, vt, head, conts in CLIPS:
    if not vt or vt == '?': continue
    u = vs.setdefault(vt, {'n': 0, 'who': set(), 'script': ' '.join([head] + conts), 'first': '%s/%s@%s' % (disc, f, hex(v))})
    u['n'] += 1
    if who: u['who'].update(who.split(','))
out = P + '/output/voice_sheet.tsv'
if os.path.exists(out) and any(l.split('\t')[2].strip() for l in open(out, encoding='utf-8').read().split('\n')[1:] if l.count('\t') >= 2):
    sys.exit('voice_sheet.tsv already has English; not overwriting')
with open(out, 'w', encoding='utf-8') as o:
    o.write('id\tvoice_text\tenglish\tspeaker\tclips\tscript_text\tfirst_seen\n')
    for k, (vt, u) in enumerate(vs.items(), 1):
        o.write('%d\t%s\t\t%s\t%d\t%s\t%s\n' % (k, vt, ','.join(sorted(u['who'])), u['n'], u['script'], u['first']))
print(len(vs), 'unique voice subtitles')
