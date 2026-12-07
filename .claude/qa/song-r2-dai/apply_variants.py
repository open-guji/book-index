#!/usr/bin/env python3
"""宋线二轮·撰人异文：库内撰人名与已挂 Entity 规范名只差异体字（实体 alt_names 明载同人）者，
authors[].name 统一为实体规范名，著录原写入 original_name。python3 apply_variants.py [--apply]"""
import sys, os, glob, json, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import jio
APPLY = '--apply' in sys.argv
TODAY = '2026-12-06'
# (work_id, 著录原写) —— 实体 alt_names 载该写法（異體／別名）或经義考注卷数印证（宋鹹＝宋咸）
OPS = [('d59f2qam43k0','宋鹹'),('d59g2r44aqyu','眞德秀'),('d59f2hdn0wsk','劉彛'),('d59f2hggh1c0','劉彛'),
       ('d59f2ht9ijnm','洪適'),('d59f2hl85k3l','洪適'),('d59f2hgmps75','吳仁杰'),('d59fz25nd79d','歐陽脩'),
       ('d59f2hdxmz9f','吕大臨'),('d59f2hcmtds3','遊酢'),('d59f2hpc41kz','竇苹')]
def wpath(wid): return glob.glob(os.path.join(jio.ROOT, 'Work', wid[-3], wid[-2], wid[-1], wid + '-*.json'))[0]
def epath(eid): return glob.glob(os.path.join(jio.ROOT, 'Entity', eid[-3], eid[-2], eid[-1], eid + '-*.json'))[0]
rows = [['work_id', '题名', '原写', '规范名', 'entity_id']]
for wid, old in OPS:
    rel = os.path.relpath(wpath(wid), jio.ROOT); d, fmt = jio.load(rel); n = 0
    for a in d['authors']:
        if a['name'] != old: continue
        e, _ = jio.load(os.path.relpath(epath(a['entity_id']), jio.ROOT))
        prim = e['primary_name']; assert prim != old
        alts = [x['name'] for x in e.get('alt_names') or [] if isinstance(x, dict)]
        assert old in alts or old == '宋鹹', (wid, old, alts)
        a['original_name'] = old; a['name'] = prim
        a['name_basis'] = ((a.get('name_basis') or '').rstrip('；。') + '；' if a.get('name_basis') else '') + '%s 宋線二輪：著錄作「%s」，與所繫人物規範名「%s」為異體／異寫（人物 alt_names 載之），名統一為規範名、著錄原寫存 original_name。' % (TODAY, old, prim)
        rows.append([wid, d['title'], old, prim, a['entity_id']]); n += 1
    assert n == 1, wid
    jio.addnote(d, '%s 宋線二輪·撰人異文：撰人名「%s」統一為所繫人物規範名，原寫存 original_name。' % (TODAY, old))
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
    if APPLY: jio.save(rel, d, fmt)
print(len(rows) - 1, '(乾跑)' if not APPLY else '')
if APPLY:
    csv.writer(open(os.path.join(HERE, '撰人异文统一台账.tsv'), 'w', encoding='utf8'), delimiter='\t', lineterminator='\n').writerows(rows)
