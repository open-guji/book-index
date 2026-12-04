# -*- coding: utf-8 -*-
"""撤回無材料的機讀樣板體 description（總負責人口徑 2026-12-04）：python3 withdraw_template.py dry|apply 清單.json [排除id檔]
清單由「樣板句式」篩出：整段 description 剔去樣板句（X撰／N卷／見著錄於／列於／原書已佚／其著錄之文／本書惟…一志著錄／賴之以存／收錄 等）後無剩餘者。
含實質句（如「諸家按語稱其佚文見引於《世說》」「清人嚴可均嘗輯之」「卷數異文」）者保留不動。
撤回時刪除 description 字段，原文記入 ai_note，bump revision 小版本。"""
import json,sys,glob,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'
L=json.load(open(sys.argv[2],encoding='utf-8'))
excl=set(open(sys.argv[3]).read().split()) if len(sys.argv)>3 else set()
n=0
out=[]
for wid,old in L:
    if wid in excl: continue
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p)
    if ((d.get('description') or {}).get('text') or '').strip()!=old.strip(): print('CHANGED',wid); continue
    out.append((wid,d['title'],old.replace('\n',' ')))
    if apply:
        new={k:v for k,v in d.items() if k!='description'}
        jio.addnote(new,'2026-12-04 晉精整：撤回機讀樣板體 description（只由著錄題名、撰人、卷數拼裝，無提要材料），原文為「%s」。'%old.replace('\n','')[:300])
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']='2026-12-04'
        jio.save(p,new,fmt)
    n+=1
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'撤回样板体清单.tsv'),'w',encoding='utf-8') as f:
    f.write('id\t题名\t原description\n')
    for r in out: f.write('\t'.join(r)+'\n')
print(n,'withdrawn' if apply else 'would withdraw')
