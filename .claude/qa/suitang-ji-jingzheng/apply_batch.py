"""隋唐集部与释道精整落库：补 description、bump revision、ai_note 记一笔。
用法（在 book-index 根目录）：python3 .claude/qa/suitang-ji-jingzheng/apply_batch.py dry|apply 批文件.py [...]
批文件内 B=[(id, 正文, 待核, sources)]。只写 description；已有 description 的条跳过；sources 须出现在本条 indexed_by。
"""
import json,sys,glob,os,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
TODAY='2026-12-04'; LABEL=os.environ.get('LABEL','隋唐集部與釋道精整第一批')
B=[]
for n in sys.argv[2:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B
apply=sys.argv[1]=='apply'; bad=0
for wid,text,note,srcs in B:
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p)
    have={e.get('source') for e in d.get('indexed_by') or []}
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    old=((d.get('description') or {}).get('text') or '').strip()
    import re
    if old and not (os.environ.get('REPLACE')=='1' and re.fullmatch(r'《[^》]{1,10}》收錄。',old)): print('HAS DESC',wid,d['title']); bad+=1; continue
    if not (50<=len(text)<=350): print('LEN',wid,d['title'],len(text))
    if apply:
        new={}
        for k,v in d.items():
            if k=='description': new['description']={'text':text,'sources':srcs}; continue
            if k in ('ai_note','revision') and 'description' not in new: new['description']={'text':text,'sources':srcs}
            new[k]=v
        if 'description' not in new: new['description']={'text':text,'sources':srcs}
        n=f'{TODAY} {LABEL}：'+('改寫佔位語 description，' if old else '補 description，')+f'據本條 indexed_by 所載各志著錄原文寫成，未引庫外材料。'
        if note: n+=' 待核：'+note
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(p,new,fmt)
print(len(B),'bad',bad)
