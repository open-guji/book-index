# -*- coding: utf-8 -*-
"""三國精整落庫：python3 apply_batch.py dry|apply 批N.py ...
批檔為 .py，內含 B=[(id, description, 待核, sources), ...]。只補 description、bump revision 小版本、
revised_at、ai_note 記一筆；有 description 者跳過。sources 須見於本條 indexed_by／emendated_by／annotated_by。"""
import json,sys,glob,os,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
mode=sys.argv[1]; B=[]
LABEL=os.environ.get('SG_LABEL','三國精整')
for n in sys.argv[2:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B
apply=mode=='apply'; TODAY='2026-12-04'; bad=0
for wid,text,note,srcs in B:
    g=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')
    if not g: print('NO FILE',wid); bad+=1; continue
    rel=g[0]; d,fmt=jio.load(rel)
    have={e.get('source') for k in ('indexed_by','emendated_by','annotated_by') for e in d.get(k) or []}
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    old=(d.get('description') or {}).get('text','').strip()
    if old and len(old)>=int(os.environ.get('SG_MAXOLD','30')): print('HAS DESC',wid,d['title']); bad+=1; continue   # 預設僅覆蓋<30字之占位語；批3 以 SG_MAXOLD=60 覆蓋過簡者
    if not (60<=len(text)<=350): print('LEN',wid,d['title'],len(text))
    if apply:
        new={}
        for k,v in d.items():
            if k=='description': new[k]={'text':text,'sources':srcs}; continue
            if k in ('ai_note','revision') and 'description' not in new: new['description']={'text':text,'sources':srcs}
            new[k]=v
        if 'description' not in new: new['description']={'text':text,'sources':srcs}
        n=f'{TODAY} {LABEL}：補 description，據本條 indexed_by 所載各志著錄原文寫成，未引庫外材料。'
        if note: n+=' 待核：'+note
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(rel,new,fmt)
print(len(B),'bad',bad)
