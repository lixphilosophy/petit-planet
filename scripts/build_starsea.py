"""  python3 scripts/build_starsea.py starsea.json data/starsea.json

starsea.json: 星野图志 星海数据（toy-catalog/starsea.json，gzip 解压后）。
地图底图、岛屿位置与图标见 data/starsea_map.json。
"""
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
M = json.load(open(root / 'data/starsea_map.json'))
items = d['items']
used = set()
hist = {h['same_region_ids'][0]: h for h in d['historical'] if h['kind'] == '友邻邂逅' and h['same_region_ids']}
regions = []
for r in d['regions']:
    m = M[str(r['id'])]
    isl, nbs = [], []
    for i in d['islets']:
        if r['id'] not in i['region_ids']:
            continue
        if i['neighbors']:
            h = hist.get(i['id'], {})
            for n in i['neighbors']:
                nbs.append({'id': n['id'], 'name': n['name'], 'islet': i['name'], 'time': h.get('time', ''), 'weather': h.get('weather', '')})
            continue
        if i['name'] not in m['pins']:
            print('no map position:', i['name']); continue
        x, y, pin = m['pins'][i['name']]
        res = {r2['field']: r2['item_ids'] for r2 in i['resources']}
        sp, pl = res.get(26, []), res.get(27, [])
        used.update(sp + pl)
        isl.append({'id': i['id'], 'name': i['name'], 'en': i['english_name'], 'type': i['type_label'] or '',
                    'later': 'stellarSeaVisitDifferentStarCount' in i['condition'], 'pos': [x, y], 'pin': pin,
                    'species': sp, 'plants': pl})
    regions.append({'id': r['id'], 'name': r['name'], 'map': m['map'], 'gates': m['gates'], 'moon': m['moon'], 'ar': m['ar'], 'neighbors': nbs, 'islets': isl})
out_items = {str(k): items[str(k)]['name'] for k in sorted(used)}
icons = sorted(int(p.stem) for p in (root / 'assets/species').glob('*.webp') if p.stem.isdigit() and int(p.stem) in used)
json.dump({'regions': regions, 'items': out_items, 'icons': icons}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print([(r['name'], len(r['islets']), [n['name'] for n in r['neighbors']]) for r in regions], len(out_items), 'items')
