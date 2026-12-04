#!/usr/bin/env python3
"""WP-9 作者实体补挂（书籍层 Work，subtype 空）：首位作者无 entity_id，名字与某人物 Entity 的 primary_name 同名且全库仅此一条，
且 Work 作者位 dynasty 经 fill_work_period.DYN 映成的 period 与该 Entity.period 相同，才挂。
    python3 plan_books.py <输出 tsv>   （再用 apply.py 写库）
作者位无 dynasty（293）、dynasty 歧义或不在映射（100）、period 不相合（54）、同名多人或无同名者不挂。"""
import glob, json, os, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
src = open(os.path.join(ROOT, 'scripts', 'fill_work_period.py'), encoding='utf-8').read().split('def bracket')[0]
ns = {}; exec(src, ns)
DYN, AMB = ns['DYN'], ns['AMB']
ANON = {'佚名', '無名氏', '失譯', '失名', '闕名', '不詳', '不详', '撰人不詳', '不著撰人', '釋氏', '缺名'}
names = collections.defaultdict(list)
for p in glob.glob(os.path.join(ROOT, 'Entity/*/*/*/*.json')):
    d = json.load(open(p, encoding='utf-8'))
    if d.get('merged_into') or d.get('subtype') != 'people': continue
    for n in {d.get('primary_name')} | {x.get('name') for x in d.get('alt_names') or [] if isinstance(x, dict)}:
        if n: names[n].append((d['id'], d.get('period'), d.get('primary_name')))
rows = []; st = collections.Counter()
for p in glob.glob(os.path.join(ROOT, 'Work/*/*/*/*.json')):
    d = json.load(open(p, encoding='utf-8'))
    if d.get('merged_into') or d.get('subtype'): continue
    a = (d.get('authors') or [None])[0]
    if not a or a.get('entity_id') or not a.get('name') or a['name'] in ANON: continue
    c = names.get(a['name'], [])
    if len(c) != 1: st['同名非唯一'] += 1; continue
    dy = a.get('dynasty')
    if not dy: st['无dynasty'] += 1; continue
    per = DYN.get(dy) if dy not in AMB else None
    if not per: st['dynasty歧义或未映射'] += 1; continue
    if c[0][1] != per: st['period不相合'] += 1; continue
    rows.append((d['id'], os.path.relpath(p, ROOT), a['name'], c[0][0], '書籍', 'b1'))
with open(sys.argv[1], 'w', encoding='utf-8') as f:
    f.write('id\tpath\tname\tentity_id\tanthology\ttier\n')
    for r in rows: f.write('\t'.join(r) + '\n')
print('可挂', len(rows), dict(st))
