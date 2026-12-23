#!/usr/bin/env python3
"""目录数据夜检指标（A11，2026-12-23）：只读，不依赖数据库。
  dup_edition_groups  同 Work 下 edition 全名相同的 Book 组数（排除泛称与丛书占位；口径同 .claude/qa/dup-books-6-20261223）
  work_no_dynasty     未并 Work 中缺 dynasty 的条数
  lost_with_books     loss_status=lost 的 Work 名下仍挂 Book 的条数（存佚矛盾）
悬空引用由 db-nightly 的 checks.sql 查。
用法：python3 scripts/catalog_metrics.py [--baseline FILE] [--json]；有指标高于基线则退出码 1（基线只降不升）。"""
import argparse, collections, glob, json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SER = ('二十四史本', '四史本', '十七史本', '二十一史本', '二十五史本', '四庫全書本', '四部叢刊本', '文淵閣', '文津閣', '文溯閣', '叢書集成')
GEN = re.compile(r'^(宋|元|明|清|民國|遼|金|唐|五代|漢|晉)?\[?[^\]]*\]$|^[清明宋元]+(刻本|抄本|寫本|刊本|刻|寫)$|^(明|清|宋|元)(代)?[刻抄寫鈔印]*本$')


def load(pattern):
    for f in glob.glob(os.path.join(ROOT, pattern)):
        try: d = json.load(open(f, encoding='utf-8'))
        except ValueError: continue
        if isinstance(d, dict) and not d.get('merged_into'): yield d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--baseline'); ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    no_dyn, lost = 0, set()
    for d in load('Work/*/*/*/*.json'):
        if not d.get('dynasty'): no_dyn += 1
        if d.get('loss_status') == 'lost': lost.add(d['id'])
    groups, lost_books = collections.Counter(), set()
    for d in load('Book/*/*/*/*.json'):
        if d.get('work_id') in lost: lost_books.add(d['work_id'])
        ed = d.get('edition')
        if isinstance(ed, str) and len(ed) >= 6 and not GEN.search(ed) and not any(s in ed for s in SER) and re.search(r'[年間朝代本刻刊鈔抄寫印活字影石]', ed):
            groups[(d.get('work_id'), ed)] += 1
    m = {'dup_edition_groups': sum(1 for v in groups.values() if v > 1), 'work_no_dynasty': no_dyn, 'lost_with_books': len(lost_books)}
    print(json.dumps(m, ensure_ascii=False) if a.json else '\n'.join('%s\t%d' % kv for kv in m.items()))
    if a.baseline and os.path.exists(a.baseline):
        base = json.load(open(a.baseline, encoding='utf-8'))
        bad = {k: (m[k], base[k]) for k in m if k in base and m[k] > base[k]}
        if bad:
            print('高于基线：', bad, file=sys.stderr); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
