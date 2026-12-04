"""撤回清·集部／叢書部分母內的「純拼裝」機讀樣板體 description（見著錄於《X》。其著錄之文…）。
總負責口徑（12-04）：無材料的機讀樣板撤回，有實質事實的保留。判準：樣板句式全由「題名／撰人／卷數／著錄志書名／志書版本說明」拼成，
且不含佚文、按語、經注之屬以外的實質性句子。含「佚文」「亡佚」「按語」者保留。
用法：python3 retract_boiler.py dry|apply ids.txt [out.tsv]   （自 book-index 根目錄；ids.txt 為分母 id）
原 description 逐字存入 ai_note，並出清單 TSV。"""
import json,sys,glob,os,re
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
BOILER=re.compile(r"^見著錄於《|其著錄之文，|列於[^。]{1,12}。其著錄")
KEEP=re.compile(r"佚文|亡佚|按語|注釋|經注之屬")
mode=sys.argv[1]; ids=open(sys.argv[2]).read().split(); out=open(sys.argv[3],'w',encoding='utf-8') if len(sys.argv)>3 else None
n=0; keep=0
for wid in ids:
    g=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')
    if not g: continue
    rel=g[0]; d,fmt=jio.load(rel)
    od=d.get('description'); ot=((od.get('text') if isinstance(od,dict) else od) or '').strip()
    if not ot or not BOILER.search(ot): continue
    if KEEP.search(ot): keep+=1; continue
    n+=1
    if out: out.write(f"{wid}\t{d['title']}\t{ot}\n")
    if mode=='apply':
        new={k:v for k,v in d.items() if k!='description'}
        jio.addnote(new,'2026-12-04 清集部精整：撤回機讀樣板體 description（純由題名、卷數、著錄志書名拼成，無實質事實）。原 description：'+ot)
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']='2026-12-04'
        jio.save(rel,new,fmt)
print('retract',n,'keep',keep)
