#!/usr/bin/env python3
"""WP-9 description 补全：Work 无 description 而 indexed_by 已载提要性原文者，把原文照写入 description（提要即来源，不改写、不凭空生成）。
    python3 fill.py [--apply] [--report DIR]

口径（2026-12-04）：
- 只取提要性著录源 WHITELIST（解题／序文引录／提要类）；仅著录卷数的志书条目（宋史／明史／清史稿艺文志、崇文总目、千頃堂）、补志考证体（補晉書藝文志等，多为引书出处）、隋志「梁有…亡」注体、释教目录译事记、欽定四庫全書總目（归 ZM）不取。
- summary 须≥30 字、不以「共 N 個版本」起首；同一 Work 多源时按 WHITELIST 先后取一条，description.sources 写该源名（与 经義考／直齋 等存量写法一致）。
- 新增 description 键，并 bump revision 小版本、revised_at；别的字段不动。
"""
import glob, json, os, re, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '.claude', 'qa'))
import jio  # noqa: E402
TODAY = '2026-12-04'
WHITELIST = ['直齋書錄解題', '郡齋讀書志', '文獻通考經籍考', '經義考', '書目答問', '續修四庫全書', '四庫全書存目叢書', '國立故宮博物院善本舊籍', '中國通俗小說書目']
def pick(d):
    best = None
    for e in d.get('indexed_by') or []:
        s = (e.get('summary') or '').strip(); src = e.get('source')
        if src not in WHITELIST or len(s) < 30 or s.startswith('共 ') or 'None' in s: continue
        r = WHITELIST.index(src)
        if best is None or r < best[0] or (r == best[0] and len(s) > len(best[1])): best = (r, s, src)
    return best
def main():
    apply = '--apply' in sys.argv
    rep = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
    st = collections.Counter(); rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'Work/*/*/*/*.json'))):
        rel = os.path.relpath(p, ROOT)
        raw = open(p, encoding='utf-8').read()
        if '"summary"' not in raw: continue
        d = json.loads(raw)
        if d.get('merged_into') or d.get('description'): continue
        b = pick(d)
        if not b: continue
        _, s, src = b
        if src == '文獻通考經籍考': s = s.replace('\n', '')
        st[src] += 1; rows.append((d['id'], d['title'], src, len(s)))
        if apply:
            d, fmt = jio.load(rel)
            new = {}
            for k, v in d.items():
                if k in ('ai_note', 'revision') and 'description' not in new: new['description'] = {'text': s, 'sources': [src]}
                new[k] = v
            if 'description' not in new: new['description'] = {'text': s, 'sources': [src]}
            rv = (d.get('revision') or '1.0.0').split('.')
            new['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); new['revised_at'] = TODAY
            jio.save(rel, new, fmt)
    print('可补', len(rows), dict(st))
    if rep:
        os.makedirs(rep, exist_ok=True)
        with open(rep + '/plan.tsv', 'w', encoding='utf-8') as f:
            f.write('id\ttitle\tsource\tlen\n')
            for r in rows: f.write('%s\t%s\t%s\t%d\n' % r)
main()
