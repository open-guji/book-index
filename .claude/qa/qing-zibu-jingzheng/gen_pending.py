#!/usr/bin/env python3
"""由各批 B 的「待核」说明生成 待核.tsv（只列疑点，不改字段）。额外手写项在 EXTRA。"""
import glob, os, sys, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..')); import jio
EXTRA = [
 ("d59f2mhzldz5", "《老子注》署陳澧，但所掛《四庫總目》提要述河上公《老子注》（兩河上公之辨），提要與條目不對應，疑誤掛；未寫 description。"),
]
rows = list(EXTRA)
for f in sorted(glob.glob(os.path.join(HERE, 'b1*.py'))):
    spec = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    rows += [(wid, n) for wid, t, s, n in m.B if n and '存入 ai_note' not in n]
with open(os.path.join(HERE, '待核.tsv'), 'w', encoding='utf-8') as o:
    o.write('id\t题名\t疑点\n')
    for wid, n in rows:
        p = glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
        d, _ = jio.load(p)
        o.write(f"{wid}\t{d['title']}\t{n}\n")
print(len(rows))
