# -*- coding: utf-8 -*-
"""南北朝二輪C：無 entity 的撰人位按「同名唯一／同朝代唯一」掛接。python3 attach_authors.py dry|apply"""
import json,sys,glob,subprocess,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'
MAP={'陳後主':'hixhii3ys742','吳均':'hixhd2h9bnvk','江總':'hixhd2h9brrf','江夏王義恭':'hixhjhtty8e8','范雲':'hixhd2h9bno8','陶弘景':'hixhd2h9bf93','齊武帝':'hixhjht6jfnk','甄鸞':'hixhd2h9bizz','天親':'hixiz0ee4b3l','陳那':'hixiz0ee4b82','龍樹':'hixin5l2goaq','馬鳴':'hixin5l2goap'}
cand=json.load(open('/tmp/nbc/noent.json',encoding='utf-8'))
rows=[];done=set()
for wid,title,name,dyn,st in cand:
    if name not in MAP or (wid,name) in done: continue
    done.add((wid,name))
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p); ch=False
    for a in d.get('authors') or []:
        if a.get('name')==name and not a.get('entity_id'):
            a['entity_id']=MAP[name]; ch=True
    if not ch: continue
    rows.append((wid,title,name,MAP[name]))
    if apply:
        jio.addnote(d,'2026-12-04 南北朝二輪C：撰人「%s」無 entity，按同名且朝代相合之唯一人物掛接 %s。'%(name,MAP[name]))
        rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']='2026-12-04'
        jio.save(p,d,fmt)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'C-作者挂接证据.tsv'),'w',encoding='utf-8') as f:
    f.write('work_id\t题名\t撰人\tentity_id\n')
    for r in rows: f.write('\t'.join(r)+'\n')
print(len(rows),'applied' if apply else 'dry')
