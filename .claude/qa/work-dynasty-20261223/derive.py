#!/usr/bin/env python3
"""A11 K2（2026-12-23）：给仍缺 dynasty 的 Work 补朝代，口径承 #3447：
首位责任者已写朝代（或其 Entity 有朝代）且两者一致、朝代名非歧义、角色不含舊題／偽／傳／疑、非叢書子目、
标题方括号朝代（[民國]／[清]／[明]）与之不矛盾才补；本批只补 dynasty，不补 period。
用法：python3 derive.py [--apply] [--limit N]；台账 ledger.tsv。"""
import argparse, collections, glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
AMB = {'宋', '魏', '周', '梁', '近代', '漢', '晉', '齊', '陳', '吳', '蜀', '秦'}
ap = argparse.ArgumentParser(); ap.add_argument('--apply', action='store_true'); ap.add_argument('--limit', type=int, default=0)
a = ap.parse_args()
ent = {}
for f in glob.glob(os.path.join(ROOT, 'Entity/*/*/*/*.json')):
    try: d = json.load(open(f, encoding='utf-8'))
    except ValueError: continue
    if d.get('subtype') == 'people' and not d.get('merged_into'): ent[d['id']] = d.get('dynasty')
works = []
per = collections.defaultdict(collections.Counter)
for f in sorted(glob.glob(os.path.join(ROOT, 'Work/*/*/*/*.json'))):
    try: d = json.load(open(f, encoding='utf-8'))
    except ValueError: continue
    if d.get('merged_into'): continue
    if d.get('dynasty') and d.get('period'): per[d['dynasty']][d['period']] += 1
    works.append((f, d))
out, n = [], 0
for f, d in works:
    if d.get('dynasty') or not d.get('authors') or '叢書子目' in (d.get('ai_note') or ''): continue
    f0 = d['authors'][0]
    if any(k in (f0.get('role') or '') for k in '舊偽傳疑'): continue
    e = ent.get(f0.get('entity_id')); dy = f0.get('dynasty') or e
    if not dy or dy in AMB or (f0.get('dynasty') and e and f0['dynasty'] != e): continue
    t = d.get('title') or ''
    if (t.startswith('[民國]') and dy != '中華民國') or (t.startswith('[清]') and dy != '清') or (t.startswith('[明]') and dy != '明'): continue
    if a.limit and n >= a.limit: break
    n += 1
    pe = None  # period 不在本批补（域外朝代不入 period，且库内朝代→period 对应有噪声）
    out.append((os.path.relpath(f, ROOT), d['id'], t, dy, pe or ''))
    if a.apply:
        d['dynasty'] = dy
        if pe: d['period'] = pe
        open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
with open(os.path.join(os.path.dirname(__file__), 'ledger.tsv'), 'w', encoding='utf-8') as o:
    o.write('path\tid\ttitle\tdynasty\tperiod\n')
    for r in out: o.write('\t'.join(r) + '\n')
print('补', len(out), '条', file=sys.stderr)
