"""Show example contexts for glyphs. Usage: ctx.py table.tsv overrides.tsv rank1,rank2,... (ranks by frequency) [n]"""
import sys, random
sys.argv += [''] * 2
exec(open('/home/user/tm/scripts/common.py', encoding='utf-8').read())
table, order = load_table(sys.argv[1], sys.argv[2])
ranks = [int(x) for x in sys.argv[3].split(',')]
n = int(sys.argv[4] or 3)
sents = load_sents()
random.seed(2)
for rk in ranks:
    g = order[rk]
    hits = [s for s in sents if g in s]
    random.shuffle(hits)
    print('#%d glyph %d now=%s' % (rk, g, table[g]))
    for s in hits[:n]:
        print('   ', ''.join(('[' + table[x] + ']') if x == g else table.get(x, '?') for x in s))
