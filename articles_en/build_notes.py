import re, json, sys
sys.path.insert(0, '/mnt/project-files/tools'); sys.path.insert(0, '/mnt/project-files/articles_en')
import articles
from articles_en import ARTICLES, HITS, LINES
DATA = '/home/user/art/data/'
out = []; md = ['# English proofreading articles (GAME06)', '',
 'Markup in the source file articles_en.py: `{typo|correction}`. The n-th typo of an article pairs with the n-th GAME06 hit id and the n-th picture record (in file order p1, p2, p3).', '']
ok = True
for a in ARTICLES:
    n = a['n']; hits = HITS[n].split(); lines = LINES[n]
    recs = []
    for pi, f in enumerate(a['files']):
        x = open(DATA + 'S%04X.XDT' % f, 'rb').read()
        recs += [(pi, f, r[1], r[3:7]) for r in articles.records(x)]
    typos = []
    paras_plain = []
    for pi, t in enumerate(a['paras']):
        for m in re.finditer(r'\{([^|}]*)\|([^}]*)\}', t):
            typos.append((pi, m.group(1), m.group(2)))
        paras_plain.append(re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', t))
    if not (len(typos) == len(hits) == len(recs) == len(lines)):
        print('COUNT', n, len(typos), len(hits), len(recs), len(lines)); ok = False
    for (pi, ty, fx), r in zip(typos, recs):
        if pi != r[0]: print('PARA', n, ty, pi, r[0]); ok = False
    art = dict(article=n, files=['S%04X.XDT' % f for f in a['files']], paragraphs=paras_plain, typos=[])
    md += ['## Article %d (%s)' % (n, ', '.join(art['files'])), '']
    for pi, t in enumerate(paras_plain):
        md += ['**Paragraph %d** (%s, %d chars)' % (pi + 1, art['files'][pi], len(t)), '', t.replace('\n', '  \n'), '']
    md += ['| # | para | typo | correction | hit | record | comment lines |', '|---|---|---|---|---|---|---|']
    for k, ((pi, ty, fx), h, r, l) in enumerate(zip(typos, hits, recs, lines)):
        art['typos'].append(dict(para=pi + 1, typo=ty, fix=fx, hit='0x' + h, record='0x%x' % r[2], jp_rect=r[3], comment_lines=l))
        md.append('| %d | %d | `%s` | `%s` | 0x%s | 0x%x | %s |' % (k + 1, pi + 1, ty, fx, h, r[2], l))
    md.append('')
    out.append(art)
json.dump(out, open('articles_en.json', 'w'), ensure_ascii=False, indent=1)
open('/mnt/project-files/notes/13_proofreading_articles_en.md', 'w').write('\n'.join(md))
print('ok' if ok else 'PROBLEMS', max(len(p) for a in out for p in a['paragraphs']))
