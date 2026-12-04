# -*- coding: utf-8 -*-
"""明·子部集部精整落库脚本。用法：python3 apply_batch.py dry|apply b1_a.py b1_b.py ...
每个批文件提供 B=[(work_id, text, 待核说明, [sources])]。
规则：description 只据本条 indexed_by 里各志著录原文写成（未引库外材料）；sources 必须出现在本条 indexed_by；
旧 description（无／占位／过简／机读样板体）整体换新，旧文原样记入 ai_note，不丢信息；字数 60–350。
"""
import json, sys, glob, os, importlib.util
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
TAG = os.environ.get('BATCH_TAG', '明代子集精整第一批')
TODAY = '2026-12-04'
B = []
for n in sys.argv[2:]:
    spec = importlib.util.spec_from_file_location('m', n); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B += m.B
apply = sys.argv[1] == 'apply'
bad = 0
for wid, text, note, srcs in B:
    p = glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d, fmt = jio.load(p)
    have = {e.get('source') for e in d.get('indexed_by') or []}
    miss = [s for s in srcs if s not in have]
    if miss: print('SRC DROP', wid, d['title'], miss); srcs = [x for x in srcs if x in have]
    old = (d.get('description') or {}).get('text') or ''
    if len(old) >= 60 and '見著錄於《' not in old and '其著錄之文' not in old and not old.startswith('本書收入'):
        print('KEEP OLD (>=60 non-boilerplate)', wid, d['title']); bad += 1; continue
    if not (60 <= len(text) <= 350): print('LEN', wid, d['title'], len(text)); bad += 1
    if apply:
        new = {}
        for k, v in d.items():
            if k == 'description': new['description'] = {'text': text, 'sources': srcs}
            else: new[k] = v
        if 'description' not in new:
            new2 = {}
            for k, v in new.items():
                if k in ('ai_note', 'revision') and 'description' not in new2: new2['description'] = {'text': text, 'sources': srcs}
                new2[k] = v
            new = new2
        n = f'{TODAY} {TAG}：補寫 description，據本條 indexed_by 所載各志著錄原文寫成，未引庫外材料。'
        if old: n += f'原 description（已換）：「{old}」'
        if note: n += ' 待核：' + note
        jio.addnote(new, n)
        rv = (d.get('revision') or '1.0.0').split('.'); new['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); new['revised_at'] = TODAY
        jio.save(p, new, fmt)
print(len(B), 'bad', bad)
