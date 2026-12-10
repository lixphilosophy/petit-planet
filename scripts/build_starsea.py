"""  python3 scripts/build_starsea.py starsea.json data/starsea.json

starsea.json: 星野图志 星海数据（toy-catalog/starsea.json，gzip 解压后）。
地图底图、岛屿位置与图标见 data/starsea_map.json。
另外合并 data/starsea_h*.json / starsea_t*.json：手动从多个资料站收集、核对的星区（格式见 docs/starsea-map-data.md）。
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
# Regions collected by hand from several sources (see each file's _sources), already in our format.
PL = {r['id']: r['n'] for r in json.load(open(root / 'data/plants.json'))}
MATN = {30161: '苹果', 30169: '李子', 30031: '树胶', 30108: '原木', 30129: '石英', 30130: '铁矿石'}
cat, rich, extra_names = {}, {}, {}
for f in sorted(root.glob('data/starsea_h*.json')) + sorted(root.glob('data/starsea_t*.json')):
    X = json.load(open(f))
    regions.append({k: X[k] for k in ('id', 'name', 'map', 'gates', 'moon', 'ar', 'neighbors', 'islets')} | {'season': X.get('season')})
    for c, lst in X['creatures'].items():
        for n, q in lst:
            cat[n] = '鱼' if c in ('河鱼', '海鱼') else c
            extra_names[n] = n
    for isl in X['islets']:
        for i in isl['species']:
            if isinstance(i, int):
                extra_names[str(i)] = items[str(i)]['name']
        for i in isl['plants']:
            if isinstance(i, str):
                extra_names[i] = i; cat[i] = '矿石'
            elif i in MATN:
                extra_names[str(i)] = MATN[i]; cat[str(i)] = '矿石' if MATN[i] in ('石英', '铁矿石') else '材料'
            else:
                extra_names[str(i)] = PL[i]
    rich.update(X.get('rich', {}))
out_items = {str(k): items[str(k)]['name'] for k in sorted(used)}
out_items.update({k: v for k, v in extra_names.items() if k not in out_items})
icons = sorted(int(p.stem) for p in (root / 'assets/species').glob('*.webp') if p.stem.isdigit() and int(p.stem) in used)
icons += sorted(int(p.stem) for p in (root / 'assets/species').glob('*.webp') if p.stem.isdigit() and p.stem in extra_names and int(p.stem) not in used)
icons += sorted(p.stem for p in (root / 'assets/species').glob('*.webp') if not p.stem.isdigit() and p.stem in extra_names)
img = {'流金石': 'assets/items/流金石.webp'}
json.dump({'regions': regions, 'items': out_items, 'icons': icons, 'cat': cat, 'rich': rich, 'img': img}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print([(r['name'], len(r['islets']), [n['name'] for n in r['neighbors']]) for r in regions], len(out_items), 'items')
