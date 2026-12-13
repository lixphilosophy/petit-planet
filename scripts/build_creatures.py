"""  python3 scripts/build_creatures.py bw_creatures.json species.json data/creatures.json

Creature atlas data. The B 站 wiki is the base for every field: its creature
pages were synced from 1.0 game data on 2026-12-10, and in-game checks agreed
with it where the fan sites still carried beta values (青带凤蝶 10.80-18.00,
熊蜂 1.6-2.4).

  bw_creatures.json  {title: wikitext} for every page in Category:生物 on
                     wiki.biligame.com/xbgd (fetched through its api.php)
  species.json       星野图志 toy-catalog species list: English names and the
                     numeric item ids the star-sea data and older icons use

data/creatures.json is the maintained copy: English names (from the catalog or
petitplanet.wiki titles), cooking notes and the 无法烹饪 flag already in it are
kept when the file is regenerated.

Icons live in assets/species/, named by catalog item id where we already had
one, otherwise by Chinese name (downloaded from the B 站 wiki, 96px webp).
"""
import json
import re
import sys
from pathlib import Path

bw_path, cat_path, out = sys.argv[1:4]
root = Path(__file__).resolve().parent.parent
icons = root / 'assets/species'

S = lambda s: s.replace('漿', '浆')  # site uses simplified Chinese throughout


def fields(text):
    m = re.search(r'\{\{生物(.*?)\n\}\}', text, re.S)
    d = {}
    for part in re.split(r'\n\|', m.group(1)):
        if '=' in part:
            k, v = part.split('=', 1)
            d[k.strip()] = v.strip()
    return d


def clean(s):
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'\{\{颜色\|[^|}]*\|([^}]*)\}\}', r'\1', s)
    return S(s.strip())


bw = {S(t): fields(c) for t, c in json.load(open(bw_path)).items() if c}

cat = {}
for x in json.load(open(cat_path)):
    s = x['species']
    if s['category'].startswith('plant'):
        continue
    cat[S(s['name'])] = (s['publicDetails'].get('englishName') or '', s['publicDetails']['itemId'])

import os
OLD = {r['n']: r for r in json.load(open(out))} if os.path.exists(out) else {}

KIND = {'捕虫': '陆地生物', '赶海、海岸区域捕获': '海岸生物', '钓鱼、河域钓取': '水生生物', '钓鱼、海域钓取': '水生生物'}
WATER = {'钓鱼、河域钓取': '河鱼', '钓鱼、海域钓取': '海鱼'}
QUAL = {'1': '', '4': 'z', '5': 'j'}

rows = []
for n, b in bw.items():
    en, item = cat.get(n, ('', None))
    sid = item if item and (icons / f'{item}.webp').exists() else n
    if not (icons / f'{sid}.webp').exists():
        sys.exit(f'missing icon for {n}')
    price = [int(p) for p in b['星级售价'].split('/')]
    lo, hi = [float(x) for x in b['尺寸'].replace('cm', '').split('-')]
    rows.append({
        'n': n, 'en': en or OLD.get(n, {}).get('en', ''), 'no': int(b['编号']),
        'c': KIND[b['获得途径']], 'w': WATER.get(b['获得途径'], ''),
        'sub': b['细分'] or b['类型'], 'q': QUAL[b['稀有度']], 'grp': S(b['分组']),
        'r': b['地区'], 'hab': b['出没地'], 'sea': b['活跃季节'], 'tm': b['出没时间'], 'wx': b['活跃天气'],
        'sz': [lo, hi], 'pr': price, 'sci': b.get('学名', ''),
        'd': clean(b['描述']), 'pedia': clean(b.get('万象科普', '')), 'first': clean(b.get('首次捕获', '')),
        'cook': b.get('烹饪限制', ''), 'rel': [S(x) for x in re.split(r'[、,，]', b.get('相关物品', '')) if x],
        'sid': sid, 'id': item,
    })

# keep hand-maintained fields (cooking notes, 无法烹饪) from the current file
for r in rows:
    o = OLD.get(r['n'], {})
    for k in ('note', 'nocook'):
        if k in o:
            r[k] = o[k]

ORDER = {'水生生物': 0, '陆地生物': 1, '海岸生物': 2}
rows.sort(key=lambda r: (ORDER[r['c']], r['no']))
json.dump(rows, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'creatures;', sum(1 for r in rows if not r['en']), 'without English name')
