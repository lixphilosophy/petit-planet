import json, sys, re, collections
src, out = sys.argv[1], sys.argv[2]
R = json.load(open(src))['recipes']
QM = {'紫色': 'z', '金色': 'j'}
def parse(i):
    if not i['requirement']:
        return {'n': i['label'], 'q': ''}
    alts = []
    q = ''
    for alt in i['requirement'].split('|'):
        names = []
        for p in alt.split('&'):
            p = p.replace('食材_', '')
            if p in QM: q = QM[p]
            else: names.append(p)
        alts.append('·'.join(names))
    return {'n': '/'.join(dict.fromkeys(alts)), 'q': q}
rank = {'': 0, 'z': 1, 'j': 2}
rows = []
for r in R:
    ings = [parse(i) for i in r['ingredients']]
    q = max((x['q'] for x in ings), key=lambda v: rank[v], default='')
    tags = r['type_tags']
    meat = '荤素' if '荤素菜' in tags else '荤' if '荤菜' in tags else '素' if '素菜' in tags else ''
    nb = r['neighbor_recipe']
    rows.append([r['name'], r['type'], r['difficulty'], r['cookware'] or '', r['stamina'], r['cooking_level'] or 0,
                 (r['flavor'] or '').replace('风味', ''), meat, q,
                 [x['n'] + ('*' + x['q'] if x['q'] else '') for x in ings],
                 [[e['name'], e['description']] for e in r['effects']],
                 r['description'] or '', nb['neighbor'] if nb else '', r['recipe_type'], r['id'], [(r['proficiency'] or {}).get(k) for k in ('per_cook','per_eat','limit')], r.get('configured_sell_price')])
# data/recipes.json is the maintained copy: keep dishes already in it that this
# dump lacks (e.g. ones added by hand from the B 站 wiki), instead of dropping them.
import os
if os.path.exists(out):
    seen = {r[0] for r in rows}
    rows += [r for r in json.load(open(out)) if r[0] not in seen]
json.dump(rows, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
c = collections.Counter(x.split('*')[0] for row in rows for x in row[9])
print(len(rows), sorted(c.items(), key=lambda t: -t[1]))
print(collections.Counter(row[7] for row in rows), collections.Counter(row[8] for row in rows))
