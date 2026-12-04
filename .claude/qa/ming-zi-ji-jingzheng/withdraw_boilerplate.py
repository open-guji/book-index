# -*- coding: utf-8 -*-
"""撤回无材料的机读样板体 description（总负责人口径 2026-12-04）。
用法：python3 withdraw_boilerplate.py dry|apply ids.json 清单.tsv
只撤整句皆由模板句（见著录于／列于／其著录之文／别无他证／某某之属所收／某撰·卷数／志书说明）拼成者；
含卷数异同、撰人事迹不载、佚文出处等一句非模板内容者不动，进待核。旧文原样记入 ai_note。
"""
import json, sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
mp = json.load(open('/tmp/mj/pathmap.json'))
ids = json.load(open(sys.argv[2])); apply = sys.argv[1] == 'apply'
rows = []
for i in ids:
    d, fmt = jio.load(mp[i]); desc = d.get('description') or {}; old = desc.get('text') or ''
    if not old: continue
    new = {k: v for k, v in d.items() if k != 'description'}
    jio.addnote(new, f'2026-12-04 明代子集精整·撤回样板体：本條 indexed_by 無提要等實質材料，原 description 僅由撰人、卷數、著錄志名等字段機械拼成，信息已在 authors／indexed_by 中，撤回以免充數。原 description（已撤）：「{old}」')
    rv = (d.get('revision') or '1.0.0').split('.'); new['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); new['revised_at'] = '2026-12-04'
    if apply: jio.save(mp[i], new, fmt)
    rows.append((i, d.get('title'), len(old)))
with open(sys.argv[3], 'w') as f:
    f.write('id\t题名\t撤回的原description字数\n')
    for r in rows: f.write('%s\t%s\t%d\n' % r)
print(len(rows))
