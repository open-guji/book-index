#!/usr/bin/env python3
"""批 2 落库：读 断代勘误计划-批2.tsv。用法（book-index 根目录）：python3 .claude/qa/modern-jingzheng/apply_batch2.py dry|apply
wanqing：《晚晴簃詩匯》單篇，modern→qing（從選本，與全庫其餘 22,348 篇一致）；resource：據所系馆藏标签之版本年／序年（≤1911）改 qing。
只改 period、period_basis、dynasty、dynasty_basis、revision、revised_at、ai_note。
"""
import sys, os, csv, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
HERE = os.path.dirname(os.path.abspath(__file__)); apply = sys.argv[1] == 'apply'; TODAY = '2026-12-04'
def path(wid): return glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
n = skip = 0
for wid, title, name, b, de, evid, kind in list(csv.reader(open(os.path.join(HERE, '断代勘误计划-批2.tsv'), encoding='utf-8'), delimiter='\t'))[1:]:
    rel = path(wid); d, fmt = jio.load(rel)
    if d.get('period') != 'modern': print('SKIP', wid, title, d.get('period')); skip += 1; continue
    life = '（%s–%s）' % (b or '?', de or '?') if (b or de) else ''
    old = d.get('period_basis') or '（無）'; olddyn = d.get('dynasty') or '（無）'
    oldshow = old.replace('據 authors[0].dynasty', '據撰人朝代').replace('據 authors[0]', '據撰人').replace('據 dynasty', '據朝代')
    if kind == 'wanqing':
        pb = ('據《晚晴簃詩匯》所收：該選本所收為清人之詩，全庫其餘 22,348 篇皆標 qing，此篇因撰人 Entity 記「中華民國」而標 modern，與同選本諸篇不一致，改從選本。撰人%s%s跨清與民國，其詩入清人選本。' % (name or '（無）', life))
        db = d.get('dynasty_basis') or '據《晚晴簃詩匯》所收'
    else:
        pb = ('edition_bound：本條所系館藏版本有「%s」，版本年或序年不晚於 1911，書成不晚於清；原判 modern（%s）與之相斥，故改。撰人%s%s跨清與民國。（撰人之代係由其 Entity 傳播而來，不足為成書之代之據。）' % (evid.split('；')[0], oldshow, name or '（無）', life))
        db = 'manual: 據館藏版本年，見 period_basis'
    d['period'] = 'qing'; d['period_basis'] = pb; d['dynasty'] = '清'; d['dynasty_basis'] = db
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
    jio.addnote(d, '%s 精整·民國批2：period 由 modern 改 qing（%s）。原值：period=modern；dynasty=%s；period_basis=「%s」，可逆。' % (TODAY, '晚晴簃詩匯諸篇一致' if kind == 'wanqing' else '館藏版本年上限相斥', olddyn, oldshow))
    if apply: jio.save(rel, d, fmt)
    n += 1
print('period 改清', n, 'skip', skip)
