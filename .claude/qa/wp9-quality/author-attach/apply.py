#!/usr/bin/env python3
"""按 plan.py 产出的 tsv 挂 authors[0].entity_id（逐条重验：作者名未变、尚无 entity_id、Entity 为非墓碑人物、Work 未并）。
    python3 apply.py <plan.tsv> [--apply] [--out 台账.tsv]"""
import argparse, csv, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import jio  # noqa: E402
ap = argparse.ArgumentParser(); ap.add_argument('plan'); ap.add_argument('--apply', action='store_true'); ap.add_argument('--out')
a = ap.parse_args()
live = set()
for f in glob.glob(os.path.join(jio.ROOT, 'Entity/*/*/*/*.json')):
    d = json.load(open(f, encoding='utf-8'))
    if d.get('subtype') == 'people' and not d.get('merged_into'): live.add(d['id'])
done = skip = 0; applied = []
for r in csv.DictReader(open(a.plan, encoding='utf-8'), delimiter='\t'):
    d, fmt = jio.load(r['path'])
    au = (d.get('authors') or [None])[0]
    if d.get('merged_into') or not isinstance(au, dict) or au.get('name') != r['name'] or au.get('entity_id') or r['entity_id'] not in live:
        skip += 1; continue
    au['entity_id'] = r['entity_id']
    if a.apply: jio.save(r['path'], d, fmt)
    done += 1; applied.append(r)
if a.out:
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('id\tpath\tname\tentity_id\tanthology\n')
        for r in applied: f.write('\t'.join(r[k] for k in ('id', 'path', 'name', 'entity_id', 'anthology')) + '\n')
print('挂接', done, '跳过', skip, '（乾跑）' if not a.apply else '')
