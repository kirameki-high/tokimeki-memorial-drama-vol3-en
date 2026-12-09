import sys
exec(open('/home/user/tm/scripts/common.py', encoding='utf-8').read())
table, order = load_table(sys.argv[1], 'fixes.tsv')
with open('fixes.tsv', 'a', encoding='utf-8') as o:
    for a in sys.argv[2:]:
        rk, ch = a.split(':')
        o.write('%d\t%s\n' % (order[int(rk)], ch))
