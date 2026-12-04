# 批2 落库：改写占位语（现有 description 不足 30 字）并补 sources；用法 python3 apply_batch2.py dry|apply b2_p1.py ...
import json,sys,glob,os,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
B=[]
for n in sys.argv[2:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B
apply=sys.argv[1]=='apply'
TODAY='2026-12-04'
bad=0
for wid,text,note,srcs in B:
    rel=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(rel)
    have={e.get('source') for k in ('indexed_by','emendated_by','annotated_by') for e in d.get(k) or []}   # 三国线教训：emendated_by／annotated_by 也算本条所载
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    old=(d.get('description') or {}).get('text') or ''
    if len(old.strip())>=30: print('HAS DESC',wid,d['title']); bad+=1; continue
    if not (60<=len(text)<=420): print('LEN',wid,d['title'],len(text))
    if apply:
        new={}
        placed=False
        for k,v in d.items():
            if k=='description': new[k]={'text':text,'sources':srcs}; placed=True; continue
            if k in ('ai_note','revision') and not placed and 'description' not in d: new['description']={'text':text,'sources':srcs}; placed=True
            new[k]=v
        if not placed: new['description']={'text':text,'sources':srcs}
        n='2026-12-04 南北朝精整第二批：改寫占位語 description（原作「%s」），據本條 indexed_by／emendated_by 所載各志著錄原文寫成，未引庫外材料。'%old if old else '2026-12-04 南北朝精整第二批：補 description，據本條所載各志著錄原文寫成，未引庫外材料。'
        if note: n+=' 待核：'+note
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(rel,new,fmt)
print(len(B),'bad',bad)
