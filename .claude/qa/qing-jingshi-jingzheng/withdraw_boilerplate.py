# 用法：python3 withdraw.py list|apply  （在 book-index 根目录跑）
# 筛出 period=qing、非 article、section 經部／史部、description 为机读样板体（見著錄於／其著錄之文）、
# 且 indexed_by 里没有《四庫總目》或《經義考》实质提要（summary≥40 字；經義考含撰人事略者亦留）的 Work：整个撤去 description（原文进 ai_note，可逆）。
# 有四库提要的留作改写队列。
import json,os,re,subprocess,sys
sys.path.insert(0,'.claude/qa'); import jio
BO=re.compile(r"見著錄於|其著錄之文")
mode=sys.argv[1]
fs=[x for x in subprocess.run(['rg','-l','-0',r'見著錄於|其著錄之文','Work','--glob','*.json'],capture_output=True,text=True).stdout.split('\0') if x]
w=[];keep=[]
for rel in sorted(fs):
    d,fmt=jio.load(rel)
    if d.get('period')!='qing' or d.get('subtype')=='article': continue
    ib=d.get('indexed_by') or []
    if not any((e.get('section') or '').startswith(('經部','史部')) for e in ib): continue
    old=((d.get('description') or {}).get('text') or '').strip()
    if not BO.search(old): continue
    sk=[e for e in ib if e.get('source') in ('欽定四庫全書總目','四庫全書總目','經義考') and len((e.get('summary') or '').strip())>=40]
    au='、'.join(a.get('name','') if isinstance(a,dict) else str(a) for a in (d.get('authors') or []))
    if sk: keep.append((d['id'],d['title'],au)); continue
    w.append((rel,d,fmt,old,au))
print('boilerplate qing 經史:',len(w)+len(keep),'撤回:',len(w),'留（有四库提要，待改写）:',len(keep))
os.makedirs('.claude/qa/qing-jingshi-jingzheng',exist_ok=True)
with open('.claude/qa/qing-jingshi-jingzheng/撤样板体-清单.tsv','w') as f:
    f.write('id\ttitle\tauthors\t原description\n')
    for rel,d,fmt,old,au in w: f.write('\t'.join([d['id'],d['title'],au,old.replace('\t',' ').replace('\n',' ')])+'\n')
with open('.claude/qa/qing-jingshi-jingzheng/留-有四库提要待改写-清单.tsv','w') as f:
    f.write('id\ttitle\tauthors\n')
    for r in keep: f.write('\t'.join(r)+'\n')
if mode=='apply':
    for rel,d,fmt,old,au in w:
        d.pop('description')
        jio.addnote(d,'2026-12-04 清代經史精整：撤「機讀樣板體」description（只復述本條 indexed_by 之著錄語、無提要等實質材料，且稱「本書之目賴之以存」，於今存或未考之書為誤）。原文：「%s」，可逆。'%old)
        rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']='2026-12-04'
        jio.save(rel,d,fmt)
    print('applied',len(w))
