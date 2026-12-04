# 用法：python3 apply_batch.py dry|apply bNN.py ...   （在 book-index 根目录或任意处跑均可）
# 只改 description（text＋sources）、revision 小版本、revised_at、ai_note 记一笔。
# 允许替换的旧 description：无、或机读样板体（「見著錄於／其著錄之文」）、或不足 60 字；其他一律跳过并报。
import json,sys,glob,os,re,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
BO=re.compile(r"見著錄於|其著錄之文")
B=[]
for n in sys.argv[2:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B
apply=sys.argv[1]=='apply'
TODAY='2026-12-04'
bad=0
for wid,text,note,srcs in B:
    g=glob.glob(os.path.join(jio.ROOT,f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json'))
    if not g: print('NO FILE',wid); bad+=1; continue
    rel=os.path.relpath(g[0],jio.ROOT)
    d,fmt=jio.load(rel)
    have={e.get('source') for e in d.get('indexed_by') or []}
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    old=((d.get('description') or {}).get('text') or '').strip()
    if old and not BO.search(old) and len(old)>=60: print('SKIP 旧desc已实',wid,d['title']); bad+=1; continue
    if not (60<=len(text)<=350): print('LEN',wid,d['title'],len(text)); bad+=1; continue
    if apply:
        new={}
        for k,v in d.items():
            if k=='description': new[k]={'text':text,'sources':srcs}; continue
            if k in ('ai_note','revision') and 'description' not in new and 'description' not in d: new['description']={'text':text,'sources':srcs}
            new[k]=v
        if 'description' not in new: new['description']={'text':text,'sources':srcs}
        n='2026-12-04 清代經史精整：據本條 indexed_by 所載《欽定四庫全書總目》提要原文改寫 description（原為%s），未引庫外材料。'%('機讀樣板體' if old else '空缺')
        if note: n+=' 待核：'+note
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(rel,new,fmt)
print(len(B),'bad',bad)
