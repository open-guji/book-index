"""秦漢精整批 2 起之落庫腳本：補 description，或改寫占位語／過簡／無 sources 之 description。
用法：python3 apply_batch2.py dry|apply 批次標籤 batch_file.py [...]
批次檔定義 B=[(wid,text,note,srcs),...]。
- 已有 description 且正文 ≥30 字者不動（防誤覆蓋）；占位語（<30 字）與空者才寫；
  若條目在批次檔 FORCE 集合內（B4 過簡、無 sources 者），亦可改寫。
- sources 只留本條 indexed_by 實有者。"""
import json,sys,glob,os,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
mode=sys.argv[1]; label=sys.argv[2]; apply=mode=='apply'
B=[]; FORCE=set()
for n in sys.argv[3:]:
    spec=importlib.util.spec_from_file_location('m',n); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); B+=m.B; FORCE|=set(getattr(m,'FORCE',()))
TODAY='2026-12-04'; bad=0; seen=set()
for wid,text,note,srcs in B:
    if wid in seen: print('DUP',wid); bad+=1; continue
    seen.add(wid)
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p)
    have={e.get('source') for e in d.get('indexed_by') or []}
    miss=[s for s in srcs if s not in have]
    if miss: print('SRC DROP',wid,d['title'],miss); srcs=[x for x in srcs if x in have]
    if not srcs: print('NO SRC',wid,d['title']); bad+=1; continue
    old=((d.get('description') or {}).get('text') or '').strip()
    if text is None: FORCE.add(wid); text=old
    if len(old)>=30 and wid not in FORCE: print('HAS DESC',wid,d['title'],len(old)); bad+=1; continue
    if not (50<=len(text)<=350) and len(text)!=len(old): print('LEN',wid,d['title'],len(text))
    if apply:
        new={}
        for k,v in d.items():
            if k=='description': new[k]={'text':text,'sources':srcs}; continue
            if k in ('ai_note','revision') and 'description' not in new: new['description']={'text':text,'sources':srcs}
            new[k]=v
        n=(f'2026-12-04 秦漢精整{label}：補 description.sources（正文不動），據本條 indexed_by。' if text==old else f'2026-12-04 秦漢精整{label}：{"改寫" if old else "補"} description，據本條 indexed_by 所載各志著錄原文寫成，未引庫外材料。'+(f'原 description「{old[:120]}」。' if old else ''))
        if note: n+=' 待核：'+note
        jio.addnote(new,n)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']=TODAY
        jio.save(p,new,fmt)
print(len(B),'bad',bad)
