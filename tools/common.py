import glob

KANA = ('ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろゎわゐゑをん'
        'ァアィイゥウェエォオカガキギクグケゲコゴサザシジスズセゼソゾタダチヂッツヅテデトドナニヌネノハバパヒビピフブプヘベペホボポマミムメモャヤュユョヨラリルレロヮワヰヱヲンヴヵヶ')
SZ = sorted(glob.glob('/root/tm/data/d1/x/GAME1/GAME*.SZ')) + sorted(glob.glob('/root/tm/data/d2/x/GAME2/GAME*.SZ'))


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


def load_table(path, overrides=''):
    rows = [l.rstrip('\n').split('\t') for l in open(path, encoding='utf-8')]
    table = {int(r[0]): r[1] for r in rows}
    freq = {int(r[0]): int(r[2]) for r in rows}
    for i, k in enumerate(KANA):
        table[i] = k
    if overrides:
        try:
            for l in open(overrides, encoding='utf-8'):
                l = l.rstrip('\n')
                if l and not l.startswith('#'):
                    a, b = l.split('\t')[:2]
                    table[int(a)] = b
        except FileNotFoundError:
            pass
    order = sorted([g for g in freq if g >= 169 and freq[g] > 0], key=lambda g: -freq[g])
    return table, order


def load_sents():
    sents = set()
    for f in SZ:
        d = open(f, 'rb').read()
        i, cur = 0, []
        while i < len(d) - 1:
            g = gidx(d[i] << 8 | d[i + 1])
            if g is not None and g < 1909:
                cur.append(g); i += 2
            else:
                if sum(1 for x in cur if x < 169) >= 2 and len(cur) >= 4:
                    sents.add(tuple(cur))
                cur = []
                i += 1
    return list(sents)
