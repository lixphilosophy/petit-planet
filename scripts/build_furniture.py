"""  python3 scripts/build_furniture.py furniture.json furniture-sets.json data/furniture.json

furniture.json / furniture-sets.json: 星野图志 toy-catalog（gzip 解压后）。
图标在 assets/furniture/<game_id>.webp（来自星野图志的家具图标）；
制作材料图标在 assets/materials/<material_id>.webp（来自 B 站星布谷地 wiki，缩到 96px）。
"""
import json
import sys

src, sets_src, out = sys.argv[1:4]
F = json.load(open(src))
S = json.load(open(sets_src))

MAIN = ['起居', '装饰物', '绿植', '功能家具', '硬装', '户外布设']


def source_group(part):
    """Collapse one obtain phrase into a filter label; the full text is kept for the detail view."""
    p = part.strip()
    fixed = {
        '格连商店购买': '格连商店', '手工图桌制作': '手工图桌制作', '完成相关备忘事项': '备忘事项',
        '星海唤舟获得': '星海唤舟', '络米电视购': '络米电视购', '万礼馆兑换': '万礼馆兑换',
        '星空街市兑换': '星空街市兑换', '万象收藏奖励': '万象收藏奖励', '铲子挖取获得': '铲子挖取',
        '友情惊喜礼盒开启获得': '友情惊喜礼盒', '在星屿与友邻游戏获得': '与友邻游戏',
        '星铃兑换奇遇纪念礼获得': '星铃兑换',
        '新春流苏好礼获得': '新春活动', '新春希希碎钱铺获得': '新春活动',
        '星礼气球礼盒概率获得': '星礼气球礼盒', '络米电视购限时购买获得': '络米电视购',
    }
    if p in fixed:
        return fixed[p]
    if p.endswith('赠礼获得'):
        return '友邻赠礼'
    if p.endswith('特别玩法获得'):
        return '友邻特别玩法'
    if '旅行惊喜箱' in p:
        return '星海旅行惊喜箱'
    if '亲密度' in p or '纪念礼' in p or '友邻事件' in p or '生日' in p:
        return '友邻亲密度与纪念'
    if '西薇' in p or '节奏挑战' in p:
        return '戏法商人与节奏挑战'
    raise SystemExit(f'unknown obtain source: {p!r}')


set_of = {}
sets = []
for s in S:
    sets.append([s['game_id'], s['chinese_name'], s['english_name']])
    for m in s['member_ids']:
        set_of[m] = s['game_id']

rows = []
for f in F:
    tags = f['category_tags']
    main = tags[0] if tags else '其他'
    if main not in MAIN and main != '其他':
        raise SystemExit(f'unknown main category: {main}')
    ob = f['obtain'] or ''
    groups = list(dict.fromkeys(source_group(p) for p in ob.split('、'))) if ob else ['暂无记录']
    rec = f['recipes'][0] if f['recipes'] else []
    rows.append({
        'id': f['game_id'], 'n': f['chinese_name'], 'en': f['english_name'] or '',
        'd': (f['description'] or '').replace('\n', ''),
        'c': main, 's': tags[1] if len(tags) > 1 else f['subcategory'] or '', 'sub': f['subcategory'] or '',
        'col': f['colors'], 'mat': f['materials'], 'size': f['size'] or '',
        'set': set_of.get(f['id']), 'ob': ob, 'og': groups,
        'rc': [[r['material_cn'], r['quantity'], r['material_id']] for r in rec],
    })

# data/furniture.json is the maintained copy: keep fields added by hand (可染色,
# 套组补正, 配方, 尺寸) and items this dump lacks, instead of overwriting them.
import os
if os.path.exists(out):
    old = json.load(open(out))
    prev = {r['n']: r for r in old['items']}
    for r in rows:
        o = prev.get(r['n'])
        if not o:
            continue
        for k in ('dye', 'set', 'rc', 'size'):
            if o.get(k) and not r.get(k):
                r[k] = o[k]
    seen = {r['n'] for r in rows}
    rows += [o for n, o in prev.items() if n not in seen]
    have = {sid for sid, _, _ in sets}
    sets += [s_ for s_ in old['sets'] if s_[0] not in have]
json.dump({'items': rows, 'sets': sets}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'furniture,', len(sets), 'sets ->', out)
