#!/usr/bin/env python3
"""C-3：按 org-plan.json 新建机构（collective，未分）Entity 并回填 Work 作者位 entity_id。
    python3 apply_org.py <org-plan.json> <台账目录> [--apply]
逐位重验（Work 非墓碑、作者位名未变、尚无 entity_id）；任一位不合则整组跳过。Work 只设 authors[slot].entity_id 并 bump 小版本、记 ai_note。"""
import argparse, datetime, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); QA = os.path.dirname(HERE)
sys.path.insert(0, QA)
import jio, mintid  # noqa: E402
TODAY = '2026-12-04'
ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('out'); ap.add_argument('--apply', action='store_true'); a = ap.parse_args()
plan = json.load(open(a.plan, encoding='utf-8')); print('载入 %d 组' % len(plan))
cache = {}
def load(rel):
    if rel not in cache: cache[rel] = jio.load(rel)
    return cache[rel]
ok, skipped = [], []
for g in plan:
    bad = None; docs = []
    for s in g['slots']:
        if not os.path.exists(os.path.join(jio.ROOT, s['path'])): bad = '文件已不在'; break
        d, fmt = load(s['path']); au = d['authors'][s['slot']] if len(d.get('authors') or []) > s['slot'] else None
        if d.get('merged_into'): bad = 'Work 已成墓碑'; break
        if not isinstance(au, dict) or au.get('name') != s['name'] or au.get('entity_id'): bad = '作者位已变'; break
        docs.append((s, d, fmt))
    if bad: skipped.append((g['name'], bad)); continue
    ok.append((g, docs))
print('可执行 %d，跳过 %d' % (len(ok), len(skipped)))
ids = mintid.mint('Entity', 'u5作者', len(ok)) if a.apply else ['(待鑄)'] * len(ok)
ledger = []
for (g, docs), eid in zip(ok, ids):
    titles = list(dict.fromkeys(s['title'] for s, _, _ in docs if s['title']))
    tl = '、'.join('《%s》' % t for t in titles[:3]) + ('等 %d 部' % len(titles) if len(titles) > 3 else '')
    note = ('清經史二輪作者線 C-3（%s）新建機構條（collective，未分）：%s之責任者「%s」為機構（%d 個作者位，朝代「清」），'
            '機構名經題名與著錄核對，非人名；用戶定「能確認身份者就建，無朝代者亦建」，將來合併比拆分容易。' % (TODAY, tl, g['name'], len(docs)))
    rec = {'schema_version': 1, 'id': eid, 'type': 'entity', 'subtype': 'collective', 'primary_name': g['name'],
           'dynasty': '清', 'dynasty_basis': '據《中國古籍總目》責任者著錄', 'ai_note': note, 'revision': '1.0.0', 'revised_at': TODAY}
    rel = mintid.path_for(eid, g['name'], 'Entity') if a.apply else None
    if a.apply:
        os.makedirs(os.path.dirname(os.path.join(jio.ROOT, rel)), exist_ok=True); assert not os.path.exists(os.path.join(jio.ROOT, rel))
        jio.save(rel, rec, (2, '\n'))
        for s, d, fmt in docs: d['authors'][s['slot']]['entity_id'] = eid
    ledger.append({'entity_id': eid, 'path': rel, 'name': g['name'], 'slots': [{'work_id': s['id'], 'path': s['path'], 'slot': s['slot'], 'title': s['title'], 'role': s['role']} for s, _, _ in docs]})
if a.apply:
    touched = {s['path'] for x in ledger for s in x['slots']}
    for rel in touched:
        d, fmt = cache[rel]
        jio.addnote(d, '清經史二輪作者線 C-3（%s）：作者位補繫新建機構條 entity_id。' % TODAY)
        rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
        jio.save(rel, d, fmt)
    miss = sum(1 for x in ledger for s in x['slots'] if jio.load(s['path'])[0]['authors'][s['slot']].get('entity_id') != x['entity_id'])
    print('写回 Work %d 部；复核缺 entity_id：%d' % (len(touched), miss)); assert miss == 0
    os.makedirs(a.out, exist_ok=True)
    json.dump(ledger, open(os.path.join(a.out, 'created.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(a.out, 'skipped.tsv'), 'w', encoding='utf-8').write('name\treason\n' + ''.join('%s\t%s\n' % r for r in skipped))
print('新建 %d 个机构 Entity，挂 %d 个作者位%s' % (len(ledger), sum(len(x['slots']) for x in ledger), '' if a.apply else '（乾跑）'))
