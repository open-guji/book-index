import pickle,json,subprocess,os,re,glob,sys,collections
sys.path.insert(0,'.claude/qa/l1-xuxiu')
from build_idx import norm_t
A,M,newA,newM=pickle.load(open('/home/user/lane/old.pkl','rb'))
hit=pickle.load(open('/home/user/lane/hit.pkl','rb'))
TODAY='2026-12-06'
JP=re.compile(r'家譜|家谱|族譜|宗譜|家志|家乘|支譜|家乘|世譜|譜')
def dump(p,d):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def bump(d):
    a,b,c=(d.get('revision') or '1.0.0').split('.'); d['revision']=f'{a}.{int(b)+1}.0'; d['revised_at']=TODAY
K=lambda e:json.dumps(e,sort_keys=True)
mchanged=[];skipjp=0
for p,new in newM.items():
    if not os.path.exists(p): continue
    par=json.loads(subprocess.run(['git','show',f'd870193^:{p}'],capture_output=True).stdout)
    cur=json.load(open(p))
    pi={K(e) for e in par.get('indexed_by',[])}; ni={K(e) for e in new.get('indexed_by',[])}
    add=[e for e in new.get('indexed_by',[]) if K(e) not in pi]; rm=pi-ni
    ci=[K(e) for e in cur.get('indexed_by',[])]
    add=[e for e in add if K(e) not in ci]; rmh=[k for k in ci if k in rm]
    if not add and not rmh: continue
    if add and JP.search(cur['title']): skipjp+=1; add=[]
    if not add and not rmh: continue
    ib=[e for e in cur['indexed_by'] if K(e) not in rmh]+add
    cur['indexed_by']=ib
    pn=par.get('ai_note') or ''; nn=new.get('ai_note') or ''
    if nn.startswith(pn) and len(nn)>len(pn) and nn[len(pn):] not in (cur.get('ai_note') or ''):
        cur['ai_note']=((cur.get('ai_note') or '')+nn[len(pn):]).replace('2026-11-12',TODAY)
    bump(cur); mchanged.append((p,cur))
nw=[];skipped=[]
for p,d in newA.items():
    if d['id'] in hit: skipped.append(d['id']); continue
    d=dict(d); d['revised_at']=TODAY
    if d.get('ai_note'): d['ai_note']=d['ai_note'].replace('2026-11-12',TODAY,1)
    nw.append((p,d))
print('M changes',len(mchanged),'skip 家谱 adds',skipjp,'new clean',len(nw))
pickle.dump((mchanged,nw),open('/home/user/lane/plan.pkl','wb'))
