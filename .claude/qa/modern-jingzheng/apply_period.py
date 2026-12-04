#!/usr/bin/env python3
"""落库：读 断代勘误计划-改清.tsv，把 period=modern 而版本确属清代的 Work 改为 qing；并撤 6 条「机读样板体」description。
用法（在 book-index 根目录）：python3 .claude/qa/modern-jingzheng/apply_period.py dry|apply
只改：period、period_basis、dynasty、dynasty_basis、revision、revised_at、ai_note；样板 description 整个移除。
"""
import sys, os, csv, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
HERE = os.path.dirname(os.path.abspath(__file__))
apply = sys.argv[1] == 'apply'
TODAY = '2026-12-04'
# 须撤的样板体 description（著录语复述，且称「本書之目賴之以存」，于今存之书为误）；authors/period 另案
DROP_DESC = ['d59f2ofm5c01', 'd59f2ofqinsx', 'd59f2ofukqgw', 'd59f2og493i9', 'd59f2og5i1vl', 'd59f2ogat342']

def path(wid): return glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
def bump(d):
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY

rows = list(csv.reader(open(os.path.join(HERE, '断代勘误计划-改清.tsv'), encoding='utf-8'), delimiter='\t'))[1:]
n = skip = 0
for wid, title, name, b, de, tok, kind in rows:
    rel = path(wid); d, fmt = jio.load(rel)
    if d.get('period') != 'modern': print('SKIP period', wid, title, d.get('period')); skip += 1; continue
    life = '（%s–%s）' % (b or '?', de or '?') if (b or de) else ''
    old = d.get('period_basis') or '（無）'; olddyn = d.get('dynasty') or '（無）'
    d['period'] = 'qing'
    d['period_basis'] = ('edition_bound：本條著錄之本有「%s」，書之成不晚於清；原判 modern（%s）與版本相斥，故改。撰人%s%s跨清與民國。'
                         '（撰人之代係由其 Entity 傳播而來，不足為成書之代之據。）') % (tok, old.replace('據 authors[0].dynasty', '據撰人朝代').replace('據 authors[0]', '據撰人'), name or '（無）', life)
    d['dynasty'] = '清'
    d['dynasty_basis'] = 'manual: 據版本「%s」，見 period_basis' % tok
    bump(d)
    jio.addnote(d, '%s 精整·民國批1：period 由 modern 改 qing（版本年上限相斥）。原值：period=modern；dynasty=%s；period_basis=「%s」，可逆。' % (TODAY, olddyn, old))
    if apply: jio.save(rel, d, fmt)
    n += 1
print('period 改清', n, 'skip', skip)
m = 0
for wid in DROP_DESC:
    rel = path(wid); d, fmt = jio.load(rel)
    if not d.get('description'): print('NO DESC', wid); continue
    old = d.pop('description')
    bump(d)
    jio.addnote(d, '%s 精整·民國批1：撤「機讀樣板體」description（只復述本條 indexed_by 之著錄語，且稱「本書之目賴之以存」，於今存或未考之書為誤）。原文：「%s」，可逆。' % (TODAY, old.get('text', '')))
    if apply: jio.save(rel, d, fmt)
    m += 1
print('撤样板 description', m)
