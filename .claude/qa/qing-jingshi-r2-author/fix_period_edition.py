#!/usr/bin/env python3
"""清·经史二轮 B：Work.period=qing 而本条 indexed_by 所列「全部版本」皆明代刻／抄本（版本题记以「明」起首且不含「清」），
且无作者位实录晚于明（生卒在 1644 后者）——按 edition_bound（版本之年不早于成书之年）改 period=ming，
并补 period_upper=ming。撰人朝代「清」与版本相斥者，Work.authors 不动，ai_note 记待核（总目撰人朝代或误）。
排除（人工判）：胡氏族譜（胡釴 1712–1775 续修，版本表不全）、《先大夫世培府君殉節述》（弘光元年＝1645 南明）、
丁澎《國語》《戰國策》（丁澎 1622–1685，崇禎刻本不应为其撰）、《[康熙]解州志》（康熙四年重修）。
用法：python3 fix_period_edition.py [--apply]   证据：period-edition-evidence.tsv"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import jio
apply = '--apply' in sys.argv
IDS = ['d59fxvjfcuf6', 'd59fxvjhuqrm', 'd59fyt6xuyo0', 'd59fyropotfk', 'd59fyru37y80', 'd59fxrvztr7l', 'd59fxv2s17gh', 'd59fxx7ma9du',
       'd59fyv4eh2bk', 'd59fxs02uj2a', 'd59fxsn3liiq', 'd59fxs6k0q2q', 'd59fxxlbsg77', 'd59fxrc273ls', 'd59f6ekq7ocn']
import glob, re
rows = ['id\ttitle\tauthors(姓名/总目朝代)\tindexed_by 版本\told_period\tnew_period']
for wid in IDS:
    rel = os.path.relpath(glob.glob(os.path.join(jio.ROOT, 'Work/%s/%s/%s/%s-*.json' % (wid[-3], wid[-2], wid[-1], wid)))[0], jio.ROOT)
    d, fmt = jio.load(rel)
    eds = []
    for ib in d.get('indexed_by') or []:
        m = re.match(r'共\s*\d+\s*個版本：(.*)', ib.get('summary') or '')
        if m: eds += [x.strip() for x in m.group(1).split('；') if x.strip()]
    assert eds and all(x.startswith('明') and '清' not in re.sub(r'（.*$', '', x) for x in eds), (wid, eds)
    assert d.get('period') == 'qing' and not d.get('merged_into')
    au = '、'.join('%s/%s' % (a.get('name'), a.get('dynasty') or '') for a in d.get('authors') or [])
    rows.append('\t'.join([wid, d['title'], au, ' ; '.join(eds)[:160], 'qing', 'ming']))
    if apply:
        d['period'] = 'ming'
        d['period_basis'] = 'edition_bound：本條著錄之版本皆為明代刻抄本（%s），書之成不晚於明；原判 qing（據 authors[0].dynasty「清」）與版本相斥，故改。撰人朝代「清」係總目著錄，與版本不合，待核。' % '；'.join(re.sub(r'（.*$', '', x) for x in eds[:2])
        if not d.get('period_upper'):
            d['period_upper'] = 'ming'; d['period_upper_basis'] = 'edition_bound：本條著錄版本皆為明代刻抄本，成書不晚於明。'
        jio.addnote(d, '2026-12-04 清代經史第二輪作者考證：indexed_by 所列版本全為明刻／抄本而 period=qing，按 edition_bound 改 period=ming（補 period_upper）；Work.authors 之朝代未動（撰人朝代與版本相斥，待核）。證據見 .claude/qa/qing-jingshi-r2-author/period-edition-evidence.tsv。')
        rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = '2026-12-04'
        jio.save(rel, d, fmt)
open(os.path.join(HERE, 'period-edition-evidence.tsv'), 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
print(len(IDS), '条', '已写' if apply else '（乾跑）')
