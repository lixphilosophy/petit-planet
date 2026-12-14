"""  python3 scripts/build_clothing.py bw_clothing.json mumu_outfits.json data/clothing.json

bw_clothing.json: B 站星布谷地 wiki 所有用 {{服饰}} 模板的页面，{页名: {"c": 原始 wikitext}}。
mumu_outfits.json: https://mumu-petitplanet.com/items/outfits.json，只拿来补英文名。
收录范围：万象收藏里的服饰，加上不在万象收藏、但有获取方式的几件（KEEP）。
图标在 assets/clothing/<名称或图片>.webp（来自 B 站 wiki，裁掉透明边后最长边 128px）。
data/clothing.json 是维护中的那一份：手动补正的套组、获取方式会保留下来。
"""
import json
import os
import re
import sys

src, mumu_src, out = sys.argv[1:4]
B = json.load(open(src))
B.pop('__template__', None)

KEEP = {'发型：前绺侧背', '发型：普通菠盖', '发型：热情短发', '发型：随性扎发', '发型：音速波盖',
        '瞳型：猫眼竖瞳', '发型：元气扎发'}
PREFIX = re.compile(r'^(发型|瞳型|眉毛)：')
# B 站页名和游戏里商店物品名写法不同的几件，用来对上 mumu 的英文名
ALIAS = {'中长碎盖': '碎盖中长发', '刘海双髻': '刘海双髻发', '斜分马尾': '斜分马尾编发', '普通菠盖': '普通菠盖头',
         '淑女双卷': '淑女双卷发', '音速波盖': '音速菠盖头', '寻梦星耀曈': '寻梦星耀瞳'}


def fields(c):
    m = re.search(r'\{\{服饰(.*?)\n\}\}', c, re.S)
    d = {}
    for part in re.split(r'\n\|', m.group(1)):
        if '=' in part:
            k, v = part.split('=', 1)
            d[k.strip()] = re.sub(r'<br\s*/?>', '', v.strip())
    return d


def split(v):
    return [x for x in re.split('[、,，]', v or '') if x]


def source_group(p):
    fixed = {
        '格连商店购买': '格连商店', '络米电视购': '络米电视购', '络米电视购限时购买获得': '络米电视购',
        '星海唤舟获得': '星海唤舟', '星空街市兑换': '星空街市兑换', '奇物商城购买获得': '奇物商城',
        '万象收藏奖励': '万象收藏奖励', '完成相关备忘事项': '备忘事项', '万礼馆兑换': '万礼馆兑换',
        '新春流苏好礼获得': '新春活动', '新春希希碎钱铺获得': '新春活动', '新春节期间限定获得': '新春活动',
        '提升配送能力获得': '提升配送能力',
    }
    if p in fixed:
        return fixed[p]
    if p.endswith('特别玩法获得'):
        return '友邻特别玩法'
    if '亲密度' in p or '纪念礼' in p or '生日' in p:
        return '友邻亲密度与纪念'
    raise SystemExit(f'unknown obtain source: {p!r}')


# mumu 的名称是繁体，页面上 data-name 里有简体；这里只按英文名对照用，缺了也不影响
en_of = {}
if os.path.exists(mumu_src):
    for x in json.load(open(mumu_src)):
        if x.get('sn'):
            en_of[x['sn']] = x.get('en') or ''

rows, sets = [], []
for title, page in B.items():
    d = fields(page['c'])
    if d.get('类别') == '套装':
        if d.get('万象收藏') == '是':
            sets.append({'n': re.sub(r'（套装）$', '', title), 'q': int(d.get('稀有度') or 0), 'ob': d.get('获得途径', ''),
                         'note': d.get('漫谈', ''), 'reward': split(d.get('集齐奖励'))})
        continue
    if d.get('万象收藏') != '是' and title not in KEEP:
        continue
    n = PREFIX.sub('', title)
    ob = split(d.get('获得途径'))
    r = {
        'n': n, 'en': en_of.get(ALIAS.get(n, n), ''),
        'c': d.get('类别', ''), 't': d.get('类型', ''), 's': d.get('细分', ''),
        'q': int(d.get('稀有度') or 0), 'd': d.get('描述', ''),
        'st': split(d.get('风格')), 'col': split(d.get('颜色')), 'mat': split(d.get('材质')),
        'ob': '、'.join(ob), 'og': list(dict.fromkeys(source_group(p) for p in ob)) or ['暂无记录'],
        'set': d.get('所属套组', ''),
        'price': d.get('售价', ''), 'buy': d.get('购买价', ''), 'rec': d.get('回收价', ''),
        'pt': d.get('收藏积分', ''), 'tool': d.get('对应工具', ''), 'nbs': d.get('同款友邻尺码', ''),
    }
    if d.get('图片'):
        r['img'] = d['图片']
    rows.append(r)

if os.path.exists(out):
    prev = {r['n']: r for r in json.load(open(out))['items']}
    for r in rows:
        o = prev.get(r['n'])
        if not o:
            continue
        for k in ('set', 'ob', 'og', 'en'):
            if o.get(k) and o[k] != ['暂无记录'] and (not r.get(k) or r[k] == ['暂无记录']):
                r[k] = o[k]
rows.sort(key=lambda r: r['n'])
json.dump({'items': rows, 'sets': sets}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'clothing,', len(sets), 'sets ->', out)
