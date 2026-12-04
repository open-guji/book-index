#!/usr/bin/env python3
"""撤回清·子部「只有题名、作者、卷数、版本」的机读样板 description（D04，库内无提要材料可改写）。
总负责人口径（12-04）：拼装句撤回（清空 description，ai_note 记原文，revision+1）；含库内可核实质事实（辑本等）的保留。
用法（仓根）：python3 .claude/qa/qing-zibu-jingzheng/withdraw_d04.py ids.txt [apply]
产出：撤回清单.tsv、保留清单.tsv（同目录）"""
import json, glob, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..')); import jio
ids = open(sys.argv[1]).read().split(); apply = len(sys.argv) > 2
KEEP = {'d59f2mtnqt4x','d59f2mubguf6','d59f2mucpsld','d59f2nhr7aps','d59f2nlbt2ip','d59f2nu0kutd','d59f2nk5o16o','d59f2nl404xs'}  # 含辑本／佚文事实
W = []; K = []
for i in ids:
    p = glob.glob(f'Work/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]
    d, fmt = jio.load(p); t = d['description']['text']
    if i in KEEP: K.append((i, d['title'], t)); continue
    W.append((i, d['title'], t))
    if apply:
        new = {k: v for k, v in d.items() if k != 'description'}
        jio.addnote(new, '2026-12-04 清·子部精整：撤回 description（機讀樣板，僅由題名、撰人、卷數、著錄志與版本拼裝，庫內無提要等實質材料）。原 description：' + t)
        rv = (d.get('revision') or '1.0.0').split('.'); new['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); new['revised_at'] = '2026-12-04'
        jio.save(p, new, fmt)
for name, rows in (('撤回清单.tsv', W), ('保留清单.tsv', K)):
    with open(os.path.join(HERE, name), 'w', encoding='utf-8') as o:
        o.write('id\t题名\t原description\n')
        for i, tt, t in rows: o.write(f'{i}\t{tt}\t{t}\n')
print('撤回', len(W), '保留', len(K))
