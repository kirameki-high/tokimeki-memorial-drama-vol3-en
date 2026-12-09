import sys
exec(open('/home/user/tm/scripts/common.py', encoding='utf-8').read())
table, order = load_table(sys.argv[1], 'fixes.tsv')
locked=set(int(l.split('\t')[0]) for l in open('fixes.tsv',encoding='utf-8'))
with open('fixes.tsv', 'a', encoding='utf-8') as o:
    for a in sys.argv[2:]:
        w, r = a.split(':')
        gs=[g for g in order if table[g]==w and g not in locked]
        if len(gs)!=1: print('ambiguous/none',w,gs); continue
        o.write('%d\t%s\n' % (gs[0], r)); locked.add(gs[0])
