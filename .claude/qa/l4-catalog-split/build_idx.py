#!/usr/bin/env python3
"""生成 split.py 要的 $SC/idx.pkl：{work_id: {t,at,a,p,src,path}}（跳过墓碑）。用法：build_idx.py <book-index 根> <输出pkl>"""
import os, sys, json, pickle
root, out = sys.argv[1], sys.argv[2]
idx = {}
for r, _, fs in os.walk(os.path.join(root, "Work")):
    for f in fs:
        if not f.endswith(".json"): continue
        p = os.path.join(r, f)
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception: continue
        if d.get("merged_into") or d.get("type") not in (None, "work"): continue
        idx[d["id"]] = dict(t=d.get("title"), at=d.get("aliases") or d.get("alt_titles") or [],
            a=[a.get("name") for a in d.get("authors", []) or [] if a.get("name")], p=d.get("period"),
            src={x.get("source") for x in d.get("indexed_by", []) or [] if isinstance(x, dict)},
            path=os.path.relpath(p, root))
pickle.dump(idx, open(out, "wb")); print(len(idx))
