# -*- coding: utf-8 -*-
"""晉精整批2落庫（替換模式）：python3 apply_batch2.py dry|apply 批2_data.py
與批1不同：Work 已有 description 但為占位語／機讀樣板體（少於60字）者，替換其 text 與 sources，
原文記入 ai_note，以便回溯；已有 ≥60 字的 description 一律不動。"""
import json,sys,glob,os,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
B=[]
for n in sys.argv[2:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B
apply=sys.argv[1]=='apply'
TODAY='2026-12-04'
bad=0
for wid,text,note,srcs in B:
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]; rel=p
    d,fmt=jio.load(rel)
    have={e.get('source') for e in d.get('indexed_by') or []}
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    old=(d.get('description') or {}).get('text','') or ''
    if len(old.strip())>=60: print('OLD TOO LONG',wid,d['title'],len(old)); bad+=1; continue
    if not (50<=len(text)<=350): print('LEN',wid,d['title'],len(text))
    auto=''
    if d.get('loss_status')=='lost' and any('今存' in (e.get('summary') or '') and '輯本' in (e.get('summary') or '') for e in d.get('indexed_by') or []):
        auto='loss_status 現為 lost，而本條 indexed_by 有「今存…輯本」之說，宜改 partially_extant 並於 loss_status_note 記輯者。'
    note2=(note+' '+auto).strip()
    if apply:
        new=dict(d); new['description']={'text':text,'sources':srcs}
        n='2026-12-04 晉精整第二批：重寫 description，據本條 indexed_by 所載各志著錄原文寫成，未引庫外材料；原 description 為「%s」。'%old.replace('\n','')[:80]
        if not old.strip(): n=n.replace('；原 description 為「」','')
        if note2: n+=' 待核：'+note2
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(rel,new,fmt)
print(len(B),'bad',bad)
