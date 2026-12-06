import sys,json,os
sys.path.insert(0,'.claude/qa')
import entity_merge as em, jio
D=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D,'pairs.py')).read())
LED=os.path.join(D,'ledger.json')
DATE='2026-12-06'
DRY='--dry' in sys.argv
led=json.load(open(LED)) if os.path.exists(LED) else []
done={x['loser'] for x in led}
for l,k,why,tag in P:
    if l in done: continue
    ld,_=jio.load(em.find_path(l)); name=ld['primary_name']
    if ld.get('merged_into'): continue
    s=em.merge(l,k,reason=why,rule='人物去重窗口（新建批同名／異寫複查，A12 2026-12-06 A11 轉來核查）',date=DATE,dry=DRY,by='A12-去重窗口')
    if DRY:
        print(l,name,'->',k,s['keeper_name'],'works',len(s['redirected_works'])); continue
    rel=em.find_path(k); kd,kf=jio.load(rel)
    have={(a if isinstance(a,str) else a.get('name')) for a in kd.get('alt_names') or []}
    if name!=kd['primary_name'] and name not in have:
        typ={'bihui':'避諱','yiti':'異體','zihao':'別名'}[tag]
        kd.setdefault('alt_names',[]).append({'name':name,'type':typ,'note':'人物去重窗口並條（A12 2026-12-06），記為著錄所見異稱'})
    for f in ('dynasty','period','dynasty_basis','period_basis','dates','native_place','native_place_basis','native_place_entity_id'):
        if not kd.get(f) and ld.get(f): kd[f]=ld[f]
    # 別名（字號）並集
    have={(a if isinstance(a,str) else a.get('name')) for a in kd.get('alt_names') or []}
    for a in ld.get('alt_names') or []:
        n=a if isinstance(a,str) else a.get('name')
        if n and n not in have and n!=kd['primary_name']:
            kd.setdefault('alt_names',[]).append(a); have.add(n)
    ld_desc=ld.get('description') or {}
    if ld_desc:
        kdesc=kd.get('description')
        if not isinstance(kdesc,dict): kdesc=kd['description']={}
        for t,v in ld_desc.items():
            if t=='sources':
                ks=kdesc.setdefault('sources',[])
                for x in v:
                    if x not in ks: ks.append(x)
            elif v and not kdesc.get(t): kdesc[t]=v
    kd['revised_at']=DATE
    jio.save(rel,kd,kf)
    led.append({'keeper':k,'loser':l,'name':name,'why':why,'redirected_works':s['redirected_works']})
    json.dump(led,open(LED,'w'),ensure_ascii=False,indent=1)
print(len(led))
