"""Re-rank OCR candidates for each kanji glyph using sentence context and a Japanese tokenizer.
Usage: lm_fix.py ocr_candidates.tsv out_table.tsv sz_files...
"""
import sys, random, collections
from sudachipy import Dictionary

KANA = ('ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろゎわゐゑをん'
        'ァアィイゥウェエォオカガキギクグケゲコゴサザシジスズセゼソゾタダチヂッツヅテデトドナニヌネノハバパヒビピフブプヘベペホボポマミムメモャヤュユョヨラリルレロヮワヰヱヲンヴヵヶ')
BAD = set('■□◆◇●○▲△▼▽')
tok = Dictionary().create()


def gidx(c):
    if c == 0x2ba3:
        return None
    if 0x20 <= (c >> 8) <= 0x3f:
        c |= 0x4000
    hi, lo = c >> 8, c & 0xff
    if hi == 0x7f and lo >= 0xad:
        return 0xff - lo
    if hi == 0x7e and lo >= 0xa9:
        return 83 + 0xff - lo
    if 0x6a <= hi <= 0x70 and lo >= 0x01:
        return 169 + (0x70ff - c) - (0x70 - hi)
    return None


cands, vis = {}, {}
for line in open(sys.argv[1], encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    i = int(p[0])
    lst = [(p[1], float(p[2]))] + [(a.rsplit(':', 1)[0], float(a.rsplit(':', 1)[1])) for a in p[3].split()]
    lst = [x for x in lst if x[0] not in BAD]
    cands[i] = [x[0] for x in lst]
    vis[i] = dict(lst)

table = {i: cands[i][0] for i in cands}
for i, k in enumerate(KANA):
    table[i] = k
LOCK=set()
import os
if os.path.exists('fixes.tsv'):
    for l in open('fixes.tsv',encoding='utf-8'):
        a,b=l.rstrip('\n').split('\t')[:2]; table[int(a)]=b; LOCK.add(int(a))

# collect sentences as glyph-index lists
sents = set()
for f in sys.argv[3:]:
    d = open(f, 'rb').read()
    i = 0
    cur = []
    while i < len(d) - 1:
        c = d[i] << 8 | d[i + 1]
        g = gidx(c)
        if g is not None and g < len(table) + 0:
            cur.append(g); i += 2
        else:
            if sum(1 for x in cur if x < 169) >= 2 and len(cur) >= 4:
                sents.add(tuple(cur))
            cur = []
            i += 1
sents = list(sents)
occ = collections.defaultdict(list)
for si, s in enumerate(sents):
    for pos, g in enumerate(s):
        if g >= 169:
            occ[g].append((si, pos))
print(len(sents), 'sentences', len(occ), 'glyphs used')

cache = {}


def lm(text):
    if text in cache:
        return cache[text]
    ms = tok.tokenize(text)
    sc = 0.0
    for m in ms:
        s = m.surface()
        if m.is_oov():
            sc -= 3.0 * len(s)
        else:
            sc -= 1.0
            if len(s) >= 2 and any('一' <= ch <= '鿿' for ch in s):
                sc += 0.6 * len(s)
    cache[text] = sc
    return sc


random.seed(1)
W = 6
LAMBDA = 25.0
glyphs = sorted(occ, key=lambda g: -len(occ[g]))
for it in range(3):
    changed = 0
    for g in glyphs:
        if g not in cands or g in LOCK:
            continue
        ctx = occ[g]
        if len(ctx) > 25:
            ctx = random.sample(ctx, 25)
        best, bestsc = None, None
        for ch in cands[g][:30]:
            tot = 0.0
            for si, pos in ctx:
                s = sents[si]
                a, b = max(0, pos - W), min(len(s), pos + W + 1)
                txt = ''.join(ch if k == pos else table.get(s[k], '?') for k in range(a, b))
                tot += lm(txt)
            tot = tot / len(ctx) + LAMBDA * vis[g][ch]
            if bestsc is None or tot > bestsc:
                best, bestsc = ch, tot
        if best != table[g]:
            table[g] = best
            changed += 1
    print('iteration', it, 'changed', changed)

with open(sys.argv[2], 'w', encoding='utf-8') as o:
    for i in sorted(table):
        o.write('%d\t%s\t%d\t%s\n' % (i, table[i], len(occ.get(i, [])), cands.get(i, [''])[0]))
