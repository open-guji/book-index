#!/usr/bin/env python3
"""隋唐集与释道二轮：对无 entity_id 的撰人位，按人工核定的（名→已有 Entity）表挂接。
只设 authors[slot].entity_id；逐位重验：Work 非墓碑、位名未变、尚无 entity_id、Entity 为非墓碑人物。
    python3 attach_r2.py [--apply]   （在仓库根运行）"""
import glob, json, os, sys
sys.path.insert(0, '.claude/qa'); import jio
MAP = {
 '世親':'hixiyyr15o92','無著':'hixiyyr15odq','陳那':'hixiz0ee4b82','釋那連提黎耶舍':'hixiyyr15odr','龍樹':'hixin5l2goaq',
 '釋澄觀':'hixio57vfrek','澄觀':'hixio57vfrek','釋鳩摩羅什':'hixhd2h9bhw7','釋般剌密帝':'hixifzux093t','釋希運':'hixifzuxmqca','希運':'hixifzuxmqca',
 '釋闍那崛多':'hixhd2h9bu5d','釋杜順':'hixifzux098l','勝友':'hixifzuy97at','釋佛陀波利':'hixifzux0950','釋伽梵達摩':'hixhd2h9borf',
 '釋達摩笈多':'hixifzux093l','釋玄奘':'hixhd2h9bntz','輸婆迦羅':'hixifzuy97g7','寶思惟':'hixi5fnr03df','釋佛陀耶舍':'hixifzux0953',
 '釋那連提耶舍':'hixifzux093a','那連提耶舍':'hixifzux093a','商羯羅主':'hixiz0ee4b3a','寶貴':'hixio58pps7y','釋寶貴':'hixio58pps7y',
 '天親':'hixiz0ee4b3l','馬鳴':'hixin5l2goap','釋懷海':'hixifzuy97cz','慧沼':'hixifzux094k','婆藪槃豆':'hixifzuy97ea','釋法海':'hixhd2h9brwb',
 '釋曇無讖':'hixhd2h9bqvb','陶弘景':'hixhd2h9bf93','元康':'hixio4r1vdgz',
 '無着':'hixiyyr15odq','大域龍':'hixiz0ee4b82','釋般剌密帝會':'hixifzux093t','邵傳':'hixhgyrw4xof',  # 無着＝無著異體；大域龍＝陳那（Dignāga）異名；「般剌密帝會」為「會譯」粘連；邵傳＝邵傅形近
 '顧錫疇':'hixhd2h9be7v','邵傅':'hixhgyrw4xof','楊齊賢':'hixhd2h9bf9s','蕭士贇':'hixhd2h9bh4v','沈德潛':'hixhd2h9bcu8','茅坤':'hixhd2h9begy','邵寶':'hixhd2h9be2k',
}
live = set()
for f in glob.glob('Entity/*/*/*/*.json'):
    d = json.load(open(f, encoding='utf-8'))
    if d.get('subtype') == 'people' and not d.get('merged_into'): live.add(d['id'])
assert all(v in live for v in MAP.values()), [v for v in MAP.values() if v not in live]
want = {l.split('\t')[0] for l in open('.claude/qa/suitang-ji-jingzheng/r2/撰人缺实体-基线.tsv', encoding='utf-8') if l.strip()}
n = 0; rows = []
for f in glob.glob('Work/*/*/*/*.json'):
    if os.path.basename(f).split('-')[0] not in want: continue
    d, fmt = jio.load(f); ch = False
    if d.get('merged_into'): continue
    for i, au in enumerate(d.get('authors') or []):
        if isinstance(au, dict) and not au.get('entity_id') and au.get('name') in MAP:
            au['entity_id'] = MAP[au['name']]; ch = True; n += 1; rows.append((d['id'], d.get('title'), au['name'], MAP[au['name']]))
    if ch and '--apply' in sys.argv: jio.save(f, d, fmt)
print('挂接', n, '位', '' if '--apply' in sys.argv else '（乾跑）')
if '--apply' in sys.argv:
    open('.claude/qa/suitang-ji-jingzheng/r2/台账-attach-r2b.tsv', 'w', encoding='utf-8').write('id\ttitle\tname\tentity_id\n' + '\n'.join('\t'.join(r) for r in rows) + '\n')
