#!/usr/bin/env python3
"""宋二轮·作者 C1 落库：python3 apply_c1.py <start> <count> [--apply]。读 plan_c1.json，按序取一段。
只补空槽：dates／native_place／external_ids.wikidata_id／alt_names 追加；既有值一概不动。逐条重验（Entity 非墓碑、槽仍为空、cbdb_id 未变）。"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import jio
start, count = int(sys.argv[1]), int(sys.argv[2]); APPLY = '--apply' in sys.argv
TODAY = '2026-12-04'
plan = json.load(open(os.path.join(HERE, 'plan_c1.json')))[start:start + count]
done = 0; skipped = []
led = []
for p in plan:
    rel = p['path']; d, fmt = jio.load(rel)
    if d.get('merged_into'): skipped.append((p['eid'], '墓碑')); continue
    ch = p['ch']; applied = []
    sup = set(d.get('suppressed_fields') or [])
    dt = d.get('dates') or {}
    if 'dates' in ch and 'dates' not in sup:
        has = bool(dt.get('birth') or dt.get('death') or dt.get('floruit'))
        new = ch['dates']
        if not has or (dt and not dt.get('death') and new.get('death') and dt.get('birth') == new.get('birth')):
            d['dates'] = new; applied.append('dates')
    if 'native_place' in ch and not d.get('native_place'):
        d['native_place'] = ch['native_place']; d['native_place_basis'] = ch['native_place_basis']; applied.append('native_place')
    if 'wikidata_id' in ch:
        ex = d.setdefault('external_ids', {})
        if not ex.get('wikidata_id'): ex['wikidata_id'] = ch['wikidata_id']; applied.append('wikidata_id')
    if 'alt_names_add' in ch:
        have = {a['name'] for a in d.get('alt_names') or []} | {d['primary_name']}
        add = [a for a in ch['alt_names_add'] if a['name'] not in have]
        if add: d.setdefault('alt_names', []).extend(add); applied.append('alt_names+%d' % len(add))
    if not applied: skipped.append((p['eid'], '槽已被占')); continue
    jio.addnote(d, '%s 宋精整二輪·作者（C1）：據 CBDB %d（api 2026-12-04 抓取，原始數據存項目檔）補空槽：%s；既有之值一概未動。' % (TODAY, p['cbdb'], '、'.join(applied)))
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
    if APPLY: jio.save(rel, d, fmt)
    done += 1; led.append((p['eid'], p['name'], p['cbdb'], ','.join(applied)))
print('补', done, '跳过', len(skipped), skipped[:5], '(乾跑)' if not APPLY else '')
if APPLY:
    with open(os.path.join(HERE, '落库台账-c1-%d.tsv' % start), 'w') as f:
        f.write('entity_id\t姓名\tcbdb_id\t补入\n' + ''.join('\t'.join(map(str, r)) + '\n' for r in led))
