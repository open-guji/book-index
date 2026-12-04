#!/usr/bin/env python3
"""清·子部精整：落库脚本。用法：apply_batch.py dry|apply batchN.py [...]
批文件定义 B = [(work_id, description_text, [sources], 待核说明), ...]。
规则：
 · 只写 description.{text,sources}、ai_note、revision/revised_at；period、authors、loss_status、拆并一律不动；
 · 原无 description，或原 description 是机读样板体（「見著錄於《…》」「其著錄之文」「本書收入《國立故宮博物院善本舊籍》」）／过简（<60 字）才可写，
   否则跳过（人写的 description 不覆盖）；被替换的原文逐字存入 ai_note，不丢信息；
 · sources 必须全部出现在本条 indexed_by，否则剔除并报告；
 · 字数 60–350，不得含审核语／字段名。
"""
import json, sys, glob, os, re, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..')); import jio
B = []
for n in sys.argv[2:]:
    spec = importlib.util.spec_from_file_location('m', n); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B += m.B
apply = sys.argv[1] == 'apply'
TODAY = '2026-12-04'
MACHINE = re.compile(r'見著錄於《|其著錄之文|本書收入《國立故宮博物院善本舊籍》|本書惟《[^》]+》一志著錄')
REVIEW = re.compile(r'⚠️|【|】|訂正前作|period 定|loss_status|period_basis|authors\[|本庫既有之判|1ev[a-z0-9]{6,}')
bad = 0; seen = set()
for wid, text, srcs, note in B:
    assert wid not in seen, wid; seen.add(wid)
    p = glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d, fmt = jio.load(p)
    have = {e.get('source') for e in d.get('indexed_by') or []}
    miss = [s for s in srcs if s not in have]
    if miss: print('SRC DROP', wid, d['title'], miss); srcs = [x for x in srcs if x in have]
    old = (d.get('description') or {})
    oldt = (old.get('text') or '').strip() if isinstance(old, dict) else str(old).strip()
    if oldt and not (MACHINE.search(oldt) or len(oldt) < 60 or len(oldt) > 350):
        print('KEEP HUMAN DESC', wid, d['title'], oldt[:40]); bad += 1; continue
    if not (60 <= len(text) <= 350): print('LEN', wid, d['title'], len(text)); bad += 1; continue
    if REVIEW.search(text): print('REVIEWWORD', wid, d['title']); bad += 1; continue
    if not srcs: print('NO SRC', wid, d['title']); bad += 1; continue
    if apply:
        new = {}
        for k, v in d.items():
            if k == 'description': continue
            if k in ('ai_note', 'revision') and 'description' not in new: new['description'] = {'text': text, 'sources': srcs}
            new[k] = v
        if 'description' not in new: new['description'] = {'text': text, 'sources': srcs}
        n = '2026-12-04 清·子部精整：' + ('改寫 description（原為機讀樣板體或過簡），' if oldt else '補 description，') + '據本條 indexed_by 所載《四庫全書總目》提要等著錄原文與總目版本著錄寫成，未引庫外材料。'
        if oldt: n += ' 原 description：' + oldt
        if note and '存入 ai_note' not in note: n += ' 待核：' + note
        jio.addnote(new, n)
        rv = (d.get('revision') or '1.0.0').split('.'); new['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); new['revised_at'] = TODAY
        jio.save(p, new, fmt)
print(len(B), 'bad', bad)
