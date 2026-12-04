# 用法：python3 .claude/qa/song-jingzheng/apply_batch.py dry|apply <batch.py>... ；仿秦汉精整 apply_batch，ai_note 文字改宋
import json,sys,glob,os,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
B=[];LABEL=''
for n in sys.argv[2:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B; LABEL=getattr(m,'LABEL','宋精整')
apply=sys.argv[1]=='apply'
TODAY='2026-12-04'
bad=0
for wid,text,note,srcs in B:
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p)
    have={e.get('source') for e in d.get('indexed_by') or []}|set((d.get('description') or {}).get('sources') or [])
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    old=(d.get('description') or {}).get('text','').strip()
    replace=getattr(m,'REPLACE',False)
    if old and not replace: print('HAS DESC',wid,d['title']); bad+=1; continue
    if not (50<=len(text)<=350): print('LEN',wid,d['title'],len(text))
    if apply:
        new={}
        for k,v in d.items():
            if k=='description': continue
            if k in ('ai_note','revision') and 'description' not in new: new['description']={'text':text,'sources':srcs}
            new[k]=v
        if 'description' not in new: new['description']={'text':text,'sources':srcs}
        n=f'{TODAY} {LABEL}：據本條 indexed_by 所載各志著錄原文寫 description，未引庫外材料。'
        if note: n+=' 待核：'+note
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(p,new,fmt)
print(len(B),'bad',bad)
