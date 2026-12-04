#!/usr/bin/env python3
"""按 attach-plan.tsv 挂 authors[i].entity_id；逐条重验（作者名未变、尚无 entity_id、Entity 非墓碑人物、Work 未并），
bump 小版本、revised_at、ai_note 记一笔。  python3 apply_attach.py attach-plan.tsv [--apply]"""
import csv, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import jio
apply = '--apply' in sys.argv; plan = sys.argv[1]
done = skip = 0
for r in csv.DictReader(open(plan, encoding='utf-8'), delimiter='\t'):
    d, fmt = jio.load(r['path']); i = int(r['author_idx'])
    g = glob.glob(os.path.join(jio.ROOT, 'Entity/%s/%s/%s/%s-*.json' % (r['entity_id'][-3], r['entity_id'][-2], r['entity_id'][-1], r['entity_id'])))
    e = json.load(open(g[0], encoding='utf-8')) if g else {}
    au = (d.get('authors') or [])
    if d.get('merged_into') or i >= len(au) or au[i].get('name') != r['name'] or au[i].get('entity_id') or e.get('merged_into') or e.get('subtype') != 'people':
        skip += 1; continue
    au[i]['entity_id'] = r['entity_id']
    jio.addnote(d, '2026-12-04 清代經史第二輪作者補挂：作者位「%s」（%s）原無 entity_id，全庫人物條 primary_name 同名唯一（%s，%s），朝代相容，據以補挂；證據見 book-index .claude/qa/qing-jingshi-r2-author/attach-plan.tsv。' % (r['name'], r['slot_dynasty'], r['entity_id'], r['entity_dynasty']))
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = '2026-12-04'
    if apply: jio.save(r['path'], d, fmt)
    done += 1
print('挂接', done, '跳过', skip, '' if apply else '（乾跑）')
