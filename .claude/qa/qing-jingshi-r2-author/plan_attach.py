#!/usr/bin/env python3
"""清·经史第二轮 C：无实体作者位挂接（同名唯一）。
分母：period=qing、非 article、indexed_by 任一条 section 以經部／史部开头的 Work；其 authors[] 中无 entity_id 的位。
口径（沿用 WP-9 书籍层同名唯一）：作者位原名＝全库人物 Entity primary_name 恰一人（非墓碑）；作者位 dynasty 与该 Entity 朝代相容
（清系位：Entity dynasty 为清／清末民初／民國／中華民國／明末清初，或 period 为 qing／modern；其余朝代须 dynasty 字面相同）；
Entity 有实录 death<1600 而作者位属清系的剔除；机构名（部局館所…）、佚名剔除。只用 primary_name，不用别名。
用法： python3 plan_attach.py > attach-plan.tsv
"""
import json, os, re, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
ORG = re.compile(r'(部|局|館|所|院|府|司|廳|衙門|公司|氏|會|處|堂|號|廠|社|署|軍|營|團|校|房|公所|佚名)$')
QD = {'清', '清末民初', '民國', '中華民國', '明末清初'}
people = collections.defaultdict(list)
for r, _, fs in os.walk(os.path.join(ROOT, 'Entity')):
    for f in fs:
        if not f.endswith('.json'): continue
        e = json.load(open(os.path.join(r, f), encoding='utf-8'))
        if e.get('subtype') == 'people' and not e.get('merged_into'): people[e['primary_name']].append(e)
rows = []
for r, _, fs in os.walk(os.path.join(ROOT, 'Work')):
    for f in fs:
        if not f.endswith('.json'): continue
        p = os.path.join(r, f)
        raw = open(p, encoding='utf-8').read()
        if '"period": "qing"' not in raw: continue
        d = json.loads(raw)
        if d.get('period') != 'qing' or d.get('subtype') == 'article' or d.get('merged_into'): continue
        secs = [(ib.get('section') or '') for ib in d.get('indexed_by') or []]
        if not any(s.startswith(('經部', '史部')) for s in secs): continue
        for i, a in enumerate(d.get('authors') or []):
            if a.get('entity_id') or not a.get('name'): continue
            nm = a['name']; dy = a.get('dynasty') or ''
            if ORG.search(nm) or nm.startswith('囗') or not dy: continue
            c = people.get(nm, [])
            if len(c) != 1: continue
            e = c[0]
            ok = (e.get('dynasty') in QD or e.get('period') in ('qing', 'modern')) if dy in QD else e.get('dynasty') == dy
            dt = e.get('dates') or {}
            if not ok or (dy in QD and dt.get('death') and dt['death'] < 1600): continue
            ai = next((ib.get('author_info') for ib in d.get('indexed_by') or [] if ib.get('author_info')), '')
            rows.append((d['id'], os.path.relpath(p, ROOT), d['title'], str(i), nm, dy, e['id'], e.get('dynasty') or '', e.get('period') or '',
                         json.dumps(dt, ensure_ascii=False), str((e.get('external_ids') or {}).get('cbdb_id') or ''), ai))
print('\t'.join(['work_id', 'path', 'title', 'author_idx', 'name', 'slot_dynasty', 'entity_id', 'entity_dynasty', 'entity_period', 'entity_dates', 'cbdb_id', 'author_info']))
for r in sorted(rows): print('\t'.join(x.replace('\t', ' ').replace('\n', ' ') for x in r))
