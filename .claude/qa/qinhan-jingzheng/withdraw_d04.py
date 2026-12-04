"""秦漢精整：機讀樣板體 description（著錄語復述拼裝句、無實質事實）撤回；有實質差異（卷數異同、注文、輯本）者換寫。
用法：python3 withdraw_d04.py dry|apply ids.tsv rewrite.py ；清單寫入 stdout（id、題名、處理、原文）。"""
import json,sys,glob,os,importlib.util
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'
spec=importlib.util.spec_from_file_location('m',sys.argv[3]); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); R={w:(t,s,n) for w,t,n,s in m.B}
ids=open(sys.argv[2]).read().split()[1:]
for w in ids:
    p=glob.glob(f'Work/{w[-3]}/{w[-2]}/{w[-1]}/{w}-*.json')[0]; d,fmt=jio.load(p)
    old=(d.get('description') or {}).get('text','')
    if not old: continue
    new={}
    act='換寫' if w in R else '撤回'
    for k,v in d.items():
        if k=='description':
            if w in R:
                new[k]={'text':R[w][0],'sources':[s for s in R[w][1] if s in {e['source'] for e in d['indexed_by']}]}
            continue
        new[k]=v
    note=f'2026-12-04 秦漢精整：{act} description——原文是據著錄語拼裝的樣板句，無本條實質事實（總負責人口徑：無材料不寫）。原文：「{old[:160]}」。'+(' 待核：'+R[w][2] if w in R and R[w][2] else '')
    jio.addnote(new,note)
    rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']='2026-12-04'
    print(w,d['title'],act,old[:60],sep='\t')
    if apply: jio.save(p,new,fmt)
