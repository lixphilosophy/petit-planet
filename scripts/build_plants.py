"""  python3 scripts/build_plants.py species.json materials.json data/plants.json

species.json: 星野图志 toy-catalog（gzip 解压后），只取 type 为「植物」的 202 条。
图标在 assets/species/<itemId>.webp（星野图志 species-icons，与星海图鉴共用）。
materials.json（星野图志 toy-catalog）用来查材料的 id；伐木掉落表见下方 WOOD / CARDS（来自 petitplanet.wiki）。
"""
import json
import re
import sys
from pathlib import Path

src, mats_src, out = sys.argv[1:4]
P = [x['species'] for x in json.load(open(src)) if x['species']['type'] == '植物']
# Felling drops per tree, from the Drop Table on each plant's page at petitplanet.wiki (Final Beta Test data).
# They match the catalog's own material sources (e.g. 原木: "苹果树、李子树、禾夏花树伐木可能获得").
# Bushes (…丛) have no drop table there. Cards are 创想卡 for these furniture items (English names, looked up below).
WOOD = {'银杏树': '银杏木', '杉树': '杉木', '苹果树': '原木', '李树': '原木', '禾夏花树': '原木', '塔法花树': '热木',
        '猴面包树': '猴面包木', '龙血树': '龙血树木', '芒果树': '热木', '牛油果树': '热木', '迎客松': '寒松木'}
RR, AS = 'Reading Room ', 'Art Studio '
CARDS = {
    '银杏树': [RR + x for x in ('Lounge Chair', 'Locker Unit', 'Wall', 'Flooring')],
    '杉树': [RR + x for x in ('Desk Clock', 'Book Stack', 'Notebook', 'Bookends')],
    '苹果树': [RR + x for x in ('Bookshelf', 'Small Bookcase', 'Large Bookcase', 'Desk')],
    '李树': [RR + x for x in ('Bookshelf', 'Small Bookcase', 'Large Bookcase', 'Desk')],
    '禾夏花树': 'Reading Room *', '塔法花树': 'Art Studio *',
    '猴面包树': [AS + x for x in ('Focus Wallpaper', 'Doodle Board', 'Paint Jar Set', 'Focus Flooring')],
    '龙血树': [AS + x for x in ('Wall Organizer', 'Greenery Wall Decor', 'Ceiling Light', 'Palette')],
    '芒果树': [AS + x for x in ('Storage Cart', 'Landscape Easel', 'Desk', 'Fabric Chair')],
    '牛油果树': [AS + x for x in ('Storage Cart', 'Landscape Easel', 'Desk', 'Fabric Chair')],
}
SPECIAL = {'仙人掌': ['仙人掌纤维'], '竹子': ['竹子']}   # only their own material (100%), no 碎木 / 树胶
MAT_ID = {m['name']: m['id'] for m in json.load(open(mats_src))['records']}
MAT_ID['寒松木'] = 30115   # not in materials.json; id from furniture recipes
FURN = {r['en']: r['id'] for r in json.load(open(Path(__file__).resolve().parent.parent / 'data/furniture.json'))['items']}

def chop_of(name):
    if name in SPECIAL:
        return [[m, MAT_ID[m]] for m in SPECIAL[name]]
    if name not in WOOD:
        return None
    return [['碎木', MAT_ID['碎木']], [WOOD[name], MAT_ID[WOOD[name]]], ['树胶', MAT_ID['树胶']]]

def cards_of(name):
    c = CARDS.get(name)
    if c is None:
        return None
    if isinstance(c, str):
        c = sorted(e for e in FURN if e.startswith(c[:-1]))
    return [FURN[e] for e in c]

FRUIT = {'苹果': 30161, '李子': 30169, '芒果': 30266, '牛油果': 30265}   # item ids (星野图志 player-items)
# Not in the catalog data; shown as 树生果实 in the in-game codex (owner's screenshots, 2026-12).
PLAYER_CONFIRMED = {'仙人掌': [['仙人掌果', 30267]], '竹子': [['竹笋', 30268]]}
DAYS_CONFIRMED = {'仙人掌': 3}   # 成熟周期 from the in-game codex screenshot
# Growth stages: the in-game codex shows 种子 + 3 stages (仙人掌/竹子 screenshots). Fextralife's Flowers and Plants page
# (petitplanet.wiki.fextralife.com/Flowers_and_Plants) gives every tree and shrub as seedling → young/sapling → full size,
# grown from a planted seed; mumu-petitplanet.com names the first two 幼苗 / 苗.
STAGES = ['种子', '幼苗', '苗', '成株']
# Stage icons: assets/stages/<id>-{0,1,2}.webp = seed / seedling / sapling (young bush), from petitplanet.wiki
# (龙血树 seed from the Bilibili wiki); stage 3 uses the plant's own icon in assets/species.

CAT = {'plant-flowers': '花卉', 'plant-crops': '作物', 'plant-environment': '环境植物', 'plant-forage': '采摘材料'}
CAT_ORDER = ['作物', '花卉', '环境植物', '采摘材料']
# Crop / flower stage icons (petitplanet.wiki): which of assets/stages/{c<seedId>|f<id>}-<k>.webp exist.
# Crops: 0 seeds, 1 seedling 1, 2 seedling 2, 3 plant. Flowers: 0 seeds, 1 shared flower-seedling.webp, 2 bud, 3 plant.
STAGE_FILES = json.load(open(Path(__file__).resolve().parent.parent / 'data/plant_stages.json'))
Q = {'black': '', 'blue': 'b', 'purple': 'z', 'orange': 'j'}


def first_sentence(s):
    return re.split(r'[。；]', s)[0].strip()


def region_group(r):
    if not r:
        return ''
    if '星屿特产' in r:
        return '星屿特产'
    return r


rows = []
for p in P:
    d = p['publicDetails']
    cat = CAT[p['category']]
    facts = d.get('plantFacts') or []
    notes = d.get('legacyPlantNotes') or ''
    row = {
        'id': d['itemId'], 'n': p['name'], 'en': d.get('englishName') or '', 'c': cat, 'q': Q[p['nameColor']],
        'd': (p['description'] or '').replace('\n', ''), 'r': p['region'] or '', 'rg': region_group(p['region']),
    }
    m = re.search(r'物品来源为([^。]+)', ' '.join(facts))
    got = m.group(1) if m else ''
    if cat == '花卉':
        fl = d['flower']
        m = re.search(r'花种为([^，。]+)', notes)
        row['kind'] = m.group(1) if m else ''
        m = re.search(r'花色为([^。]+)', ' '.join(facts))
        row['color'] = m.group(1) if m else ''
        row['plant'] = fl['plant']['name']
        row['bud'] = fl['bud']['name']
        if fl.get('seed'):
            row['seed'] = fl['seed']['name']
            row['seedSrc'] = fl['seed'].get('sources') or []
        m = re.search(r'可用(\S+?)和(\S+?)(杂交|自交)培育', notes)
        if m:
            row['breed'] = [m.group(1), m.group(2), m.group(3)]
        have = STAGE_FILES.get(f"f{d['itemId']}", [])
        # Bred flowers have no seed; their stages start at the bud (no source shows them as seedlings).
        row['stg'] = ([['种子', f"stages/f{d['itemId']}-0"]] if 0 in have else [['种子', None]]) + [['幼苗', 'stages/flower-seedling']] if fl.get('seed') else []
        row['stg'] += [[lab, f"stages/f{d['itemId']}-{k}"] for k, lab in ((2, '花苞'), (3, '花株')) if k in have]
        if row.get('seedSrc'):
            row['src'] = '种子：' + '、'.join(row['seedSrc'])
        elif m:
            row['src'] = (f'{m.group(1)}自交培育' if m.group(3) == '自交' else f'{m.group(1)} × {m.group(2)} 杂交')
        else:
            row['src'] = got or '花朵培育'
    elif cat == '作物':
        cr = d['crop']
        srcs = [first_sentence(s) for s in cr.get('seedSources') or []]
        srcs = [s for s in srcs if s and not s.startswith('公测') and not s.startswith('种子奖励池')]
        row.update({
            'seedId': cr['seedId'], 'seed': cr['seedName'], 'days': cr.get('dailyStages'),
            'harvest': cr.get('baseHarvestCount'), 'lv': cr.get('unlockLevel'),
            'unlock': cr.get('unlockObjectives') or [], 'fert': cr.get('fertilizers') or [],
            'rule': d.get('growthRule') or '', 'seedSrc': srcs,
        })
        row['src'] = '种子：' + '、'.join(srcs[:1]) if srcs else '种植'
        have = STAGE_FILES.get(f"c{cr['seedId']}", [])
        row['stg'] = [[lab, f"stages/c{cr['seedId']}-{k}"] for k, lab in enumerate(['种子', '幼苗', '苗', '成株']) if k in have]
    else:
        row['src'] = got.replace('获得', '') or '采集'
        ch = chop_of(p['name'])
        if ch:
            row['chop'] = ch
        cd = cards_of(p['name'])
        if cd:
            row['cards'] = cd
        mm = re.search(r'会结出成熟的(.+?)。', p['description'] or '')   # e.g. 成熟的苹果树，会结出成熟的苹果。
        if mm:
            row['fruit'] = [[mm.group(1), FRUIT[mm.group(1)]]]
        if cat == '环境植物':
            row['stg'] = [[lab, f"stages/{d['itemId']}-{k}" if k < 3 else f"species/{d['itemId']}"] for k, lab in enumerate(STAGES)]
            if p['name'] in DAYS_CONFIRMED:
                row['days'] = DAYS_CONFIRMED[p['name']]
        if p['name'] in PLAYER_CONFIRMED:
            row['fruit'] = row.get('fruit', []) + PLAYER_CONFIRMED[p['name']]
    rows.append(row)

rows.sort(key=lambda r: CAT_ORDER.index(r['c']))   # stable: keeps catalog order inside each type
json.dump(rows, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
missing = (set(WOOD) | set(SPECIAL) | set(CARDS)) - {r['n'] for r in rows}
if missing: raise SystemExit(f'drop table names not matched: {missing}')
print(len(rows), 'plants ->', out)
