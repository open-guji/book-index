"""明經史精整落库：补／换 description。用法：python3 apply_batch.py dry|apply [--label 批1] batchN.py ...
规则：
 · 无 description → 补写；有 description 但是占位语（<60 字）或机读样板体（「見著錄於《…》…其著錄之文」）→ 换写，旧文记入 ai_note；
   其余有实质 description 的条一律跳过（HAS DESC）。
 · sources 只保留确在本条 indexed_by（或旧 description.sources）中的志书名，缺的丢弃并报 SRC DROP。
 · 只动 description、ai_note、revision、revised_at；period/authors/loss_status 一概不动，疑点写进 ai_note「待核」。
"""
import json,sys,glob,os,re,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
args=sys.argv[1:]; mode=args.pop(0); label='批1'
if args and args[0]=='--label': args.pop(0); label=args.pop(0)
B=[]
for n in args:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B
apply=mode=='apply'; TODAY='2026-12-04'
BOIL=re.compile(r'見著錄於《|其著錄之文，|^本書收入《國立故宮博物院善本舊籍》')
bad=0; done=0
for wid,text,note,srcs in B:
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p)
    have={e.get('source') for e in d.get('indexed_by') or []}|set((d.get('description') or {}).get('sources') or [])   # 旧 description 已列之 source（如故宫善本目录，其条已併入 ai_note）可保留
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    old=((d.get('description') or {}).get('text') or '').strip()
    if old and not (len(old)<60 or BOIL.search(old)): print('HAS DESC',wid,d['title']); bad+=1; continue
    if not (60<=len(text)<=350): print('LEN',wid,d['title'],len(text))
    if not apply: done+=1; continue
    new={}
    for k,v in d.items():
        if k=='description': continue
        if k in ('ai_note','revision') and 'description' not in new: new['description']={'text':text,'sources':srcs}
        new[k]=v
    if 'description' not in new: new['description']={'text':text,'sources':srcs}
    n=f'{TODAY} 明經史精整{label}：'+('換寫 description，' if old else '補 description，')+'據本條 indexed_by 所載各志著錄原文與四庫提要寫成，未引庫外材料。'
    if old: n+=f'舊文：「{old}」。'
    if note: n+=' 待核：'+note
    jio.addnote(new,n)
    rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
    jio.save(p,new,fmt); done+=1
print(len(B),'done',done,'skip',bad)
