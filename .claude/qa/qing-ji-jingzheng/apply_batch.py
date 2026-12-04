"""清·集部／叢書部精整落庫：據本條 indexed_by 的《四庫總目》提要等改寫 description。
用法：python3 apply_batch.py dry|apply 批1a.py 批1b.py …   （從 book-index 根目錄執行）
只覆蓋三類舊 description：無、機讀樣板體、短於 60 字；人寫的一律跳過（KEEP HUMAN）。原文逐字進 ai_note。"""
import json,sys,glob,os,re,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
BOILER=re.compile(r"^見著錄於《|其著錄之文，|列於[^。]{1,12}。其著錄")
B=[]
for n in sys.argv[2:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B
apply=sys.argv[1]=='apply'; TODAY='2026-12-04'; bad=0
for wid,text,note,srcs in B:
    g=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json'); 
    if not g: print('NOFILE',wid); bad+=1; continue
    rel=g[0]; d,fmt=jio.load(rel)
    have={e.get('source') for e in d.get('indexed_by') or []}
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    od=d.get('description'); ot=((od.get('text') if isinstance(od,dict) else od) or '').strip()
    if ot and not (BOILER.search(ot) or len(ot)<60): print('KEEP HUMAN',wid,d['title']); bad+=1; continue
    if not (60<=len(text)<=350): print('LEN',wid,d['title'],len(text))
    if re.search(r"⚠️|【|】|period|loss_status|authors\[",text): print('REVIEWWORD',wid)
    if apply:
        new={}
        for k,v in d.items():
            if k=='description': continue
            if k in ('ai_note','revision') and 'description' not in new: new['description']={'text':text,'sources':srcs}
            new[k]=v
        if 'description' not in new: new['description']={'text':text,'sources':srcs}
        n='2026-12-04 清集部精整第一批：據本條 indexed_by 所載《四庫全書總目》提要改寫 description，未引庫外材料。'
        if ot: n+=' 原 description：'+ot
        if note: n+=' 待核：'+note
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(rel,new,fmt)
print(len(B),'bad',bad)
