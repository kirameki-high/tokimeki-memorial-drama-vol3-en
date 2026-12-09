"""Extract script lines from GAMExx.SZ. Usage: dump3.py glyph_table.tsv out.tsv"""
import sys
sys.path.insert(0, '/home/user/tm/scripts')
from textcodec import decode_at
exec(open('/home/user/tm/scripts/common.py', encoding='utf-8').read())
T = {}
for l in open(sys.argv[1], encoding='utf-8').read().splitlines()[1:]:
    g, ch = l.split('\t')[:2]
    T[int(g)] = ch
out = open(sys.argv[2], 'w', encoding='utf-8')
out.write('id\tdisc\tfile\toffset\tbytes\tjapanese\n')
n = 0
for f in SZ:
    disc = '1' if '/d1/' in f else '2'
    name = f.rsplit('/', 1)[-1]
    d = open(f, 'rb').read()
    i = 0
    while i < len(d) - 1:
        j, s, kana = i, '', 0
        while j < len(d) - 1:
            r = decode_at(d, j)
            if r is None:
                break
            k, v, ln = r
            if k == 'g':
                s += T[v]; kana += v < 169
            elif k == 'a':
                s += v
            else:
                s += '{n}'
            j += ln
        if kana >= 2 and j - i >= 6:
            n += 1
            out.write('%d\t%s\t%s\t0x%05x\t%d\t%s\n' % (n, disc, name, i, j - i, s))
            i = j
        else:
            i += 1
print(n, 'lines')
