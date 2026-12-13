"""  python3 scripts/build_neighbors.py neighbors.json data/neighbors.json

Only invitable/seasonal neighbors in the current release are kept.
Gift data uses only current config (喜爱 / 反感 items); old-test category
preferences in `previous` are ignored.
"""
import json
import sys

src, out = sys.argv[1], sys.argv[2]
from pathlib import Path
# data/neighbors.json is the maintained copy: hand-collected fields (自我介绍,
# 好感/反感词条, 故事标题, 职业) are carried over from it.
import os
EXTRA = {n['name']: n for n in json.load(open(out))} if os.path.exists(out) else {}
N = json.load(open(src))['neighbors']
# Star-sea skills where the catalog's old-test `previous` data disagrees with
# the 1.0 config (xi-kari.cn, planettender.com agree on these).
SKILL_FIX = {
    '多杰朗': ('伐木专家、赶海专家；爱好钓鱼', '捕虫'),
    '绵朵莉': ('采收专家；爱好伐木、捕虫', ''),
}
ART = {1010, 1017, 1008, 1013, 1011, 1009, 12, 1018, 11, 1019, 16, 1007, 7, 3}

rows = []
for n in N:
    p = n.get('previous') or {}
    if p.get('身份') in ('三测未实装', '剧情常驻'):
        continue
    gifts = {g['kind']: [i['name'] for i in g['items']] for g in n['gifts']}
    r = n.get('recipe') or {}
    mem = n.get('mementos') or {}
    rows.append({
        'id': n['id'], 'name': n['name'], 'en': n['englishName'],
        'birthday': n['birthday'], 'role': p.get('身份') or '',
        'galaxy': {'Norvan': '诺森'}.get(p.get('所属星系'), p.get('所属星系') or ''), 'job': p.get('职业') or EXTRA.get(n['name'], {}).get('job', ''),
        'meet': p.get('初遇条件') or '', 'move': p.get('入住条件') or '',
        'skill': SKILL_FIX.get(n['name'], (p.get('星海专长') or '',))[0], 'weak': SKILL_FIX[n['name']][1] if n['name'] in SKILL_FIX else p.get('不擅长') or '',
        'love': gifts.get('喜爱', []), 'hate': gifts.get('反感', []),
        'recipe': r.get('name') or '', 'outfit': r.get('outfit') or '',
        'abilities': [[a['level'], a['name'], a['description']] for a in n['abilities']],
        'nicknames': [x['name'] for x in n['nicknames']],
        'memos': [m['title'] for m in n['bondMemos'] if m.get('title')],
        'letters': [[l['days'], l['title']] for l in n['friendshipLetters']],
        'token': mem.get('token') or '',
        'rewards': [[x['stage'], x['item'], x['count']] for x in mem.get('rewards', [])],
        'art': n['id'] in ART,
        **{k: EXTRA.get(n['name'], {}).get(k, d) for k, d in (('intro', ''), ('like', []), ('hateCat', []), ('stories', []))},
    })
json.dump(rows, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), [r['name'] for r in rows])
