#!/usr/bin/env python3
"""宋线精整·撰人异文第二批：宋 Work 的 authors[].name 与所挂 Entity 规范名只差异体字（单字、白名单字对）、
Entity 朝代为宋且与 Work 一致者，名统一为规范名、原写存 original_name。
python3 apply_variants2.py <批号> [--apply]；候选来自全库扫描（authors.name != Entity.primary_name）。"""
import sys, os, glob, json, csv, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import jio
BATCH = sys.argv[1]; APPLY = '--apply' in sys.argv
TODAY = '2026-12-07'
W = set('遊游 脩修 適适 岩巖 嶽岳 眞真 吕呂 朴樸 隣鄰 黄黃 鬱郁 呉吳 栢柏 豐丰 顏顔 䕫夔 㸃點 沉沈 湻淳 榦幹 頴穎 祗祇 税稅 㑹會 愼慎 无無 曽曾 髙高 鎭鎮 淸清 渉涉 彦彥 宫宮 禼卨 禄祿 虚虛 鳯鳳 袚祓 准準 黙默 庻庶 鹹咸 翺翱 嵓巖 濳潛 杰傑 鑑鑒 榖穀 寔實'.split())
W |= {w[::-1] for w in W}
SKIP = {'吳孜', '李朴', '倪朴', '楊伯巖', '李之彦', '李吕', '黄敏'}   # 人物主名取舍或同名多人风险，留待核
def find(base, i): return glob.glob(os.path.join(jio.ROOT, base, i[-3], i[-2], i[-1], i + '-*.json'))[0]
def cands():
    cache = os.path.join(HERE, '.cands.json')
    if os.path.exists(cache): return json.load(open(cache))
    ents = {}; out = []
    for f in glob.glob(os.path.join(jio.ROOT, 'Work', '*', '*', '*', '*.json')):
        w = json.load(open(f))
        if w.get('period') != 'song': continue
        for a in w.get('authors') or []:
            eid = a.get('entity_id')
            if not eid or a['name'] in SKIP: continue
            if eid not in ents:
                try: ents[eid] = json.load(open(find('Entity', eid)))
                except IndexError: ents[eid] = None
            e = ents[eid]
            if not e or e.get('period') != 'song' or a['name'] == e['primary_name'] or 'original_name' in a: continue
            x, y = a['name'], e['primary_name']
            if len(x) != len(y): continue
            d = [p + q for p, q in zip(x, y) if p != q]
            if len(d) == 1 and d[0] in W: out.append([w['id'], x])
    json.dump(out, open(cache, 'w'), ensure_ascii=False); return out
if __name__ == '__main__':
    ALL = cands()
    ids = json.load(open(os.path.join(HERE, 'batch%s.json' % BATCH))) if os.path.exists(os.path.join(HERE, 'batch%s.json' % BATCH)) else None
    OPS = ALL if ids is None else [o for o in ALL if o[0] in ids]
    rows = [['work_id', '题名', '原写', '规范名', 'entity_id', '实体alt_names载之']]
    for wid, old in OPS:
        rel = os.path.relpath(find('Work', wid), jio.ROOT); d, fmt = jio.load(rel)
        for a in d['authors']:
            if a['name'] != old: continue
            e, _ = jio.load(os.path.relpath(find('Entity', a['entity_id']), jio.ROOT))
            prim = e['primary_name']; assert e.get('period') == d.get('period') == 'song'
            alts = [x['name'] if isinstance(x, dict) else x for x in e.get('alt_names') or []]
            a['original_name'] = old; a['name'] = prim
            a['name_basis'] = ((a.get('name_basis') or '').rstrip('；。') + '；' if a.get('name_basis') else '') + '%s 宋線精整：著錄作「%s」，與所繫人物規範名「%s」僅異體字之別（朝代同為宋），名統一為規範名、著錄原寫存 original_name。' % (TODAY, old, prim)
            rows.append([wid, d['title'], old, prim, a['entity_id'], '是' if old in alts else '否'])
        jio.addnote(d, '%s 宋線精整·撰人異文：撰人名「%s」統一為所繫人物規範名，原寫存 original_name。' % (TODAY, old))
        rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
        if APPLY: jio.save(rel, d, fmt)
    print(len(rows) - 1)
    if APPLY: csv.writer(open(os.path.join(HERE, '撰人异文统一台账-批%s.tsv' % BATCH), 'w', encoding='utf8'), delimiter='\t', lineterminator='\n').writerows(rows)
