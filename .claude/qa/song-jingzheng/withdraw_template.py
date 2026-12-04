# 撤回无材料的机读样板体 description（口径：总负责人 2026-12-04）。用法：python3 withdraw_template.py dry|apply 撤回样板体清单.tsv（id、题名、原description 三列）
import json,sys,glob,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
rows=[(l.split('\t')[0],l.rstrip('\n').split('\t',2)[2],None) for l in open(sys.argv[2],encoding='utf-8').read().splitlines()[1:]]; apply=sys.argv[1]=='apply'
n=0
for wid,text,_ in rows:
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p)
    if (d.get('description') or {}).get('text')!=text.replace(' ',' ') and (d.get('description') or {}).get('text','').replace('\n',' ')!=text: print('CHANGED',wid); continue
    n+=1
    if apply:
        new={k:v for k,v in d.items() if k!='description'}
        jio.addnote(new,'2026-12-04 宋精整：撤回機讀樣板體 description（純由題名、撰人、卷數與著錄語拼裝，無提要材料；原文見 .claude/qa/song-jingzheng/撤回样板体清单.tsv）。')
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']='2026-12-04'
        jio.save(p,new,fmt)
print(n)
