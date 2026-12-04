# 隋唐二輪 B/C：作者 Entity 朝代誤標與誤繫之訂正。dry|apply
import json,sys,glob,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'; T='2026-12-04'
def P(kind,i): return glob.glob(f'{kind}/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]
def bump(d):
    rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']=T
log=['對象\t改動\t依據']
# 1 李察→李文察（明）：四部樂書被錯繫唐人李察（CBDB 174039，卒723，pending_accept 未確證）
E1='hixhd2h9biex'
p=P('Entity',E1); d,f=jio.load(p)
why1='總目作者項「明李文察撰」（古樂筌蹄、興樂要論，李氏樂書六種本）；國史經籍志四書（古樂筌蹄、興樂要論、青宮樂調、律呂新書補注）連列，皆《李氏樂書》之屬；原繫 CBDB 174039（唐人，卒723，match 為 pending_accept auto_ambig）非此人'
log.append(f'Entity {E1}\t李察→李文察，dynasty 唐→明，period→ming；去 cbdb_id／wikidata_id／death／native_place（屬唐人李察）\t{why1}')
if apply:
    d['primary_name']='李文察'; d.setdefault('alt_names',[]).append({'name':'李察','type':'異體','note':'《國史經籍志》寫法'})
    d['dynasty']='明'; d['dynasty_basis']='據總目作者項「明李文察撰」'; d['period']='ming'; d['period_basis']='據總目作者項「明李文察撰」'
    for k in ('external_ids','external_ids_meta','native_place','native_place_entity_id','native_place_basis','dates'): d.pop(k,None)
    jio.addnote(d,f'{T} 隋唐精整二輪B：原誤繫唐人李察（CBDB 174039，卒723，匹配為 pending_accept auto_ambig，未經核實），與其名下四書（古樂筌蹄、興樂要論、青宮樂調、律呂新書補注）不合。據總目「明李文察撰」改名李文察、定明代，去 CBDB／Wikidata 繫連與生卒籍貫；李文察本人之 CBDB 對齊待核。')
    bump(d); jio.save(p,d,f)
for w in ('d59f28jtkhz7','d59f28m9lf5s','d59f28l27fno','d59f28m818g2'):
    p=P('Work',w); d,f=jio.load(p)
    log.append(f'Work {w} {d["title"]}\tperiod→ming，authors[0] 李察→李文察\t同上')
    if apply:
        for a in d.get('authors',[]):
            if a.get('entity_id')==E1: a['name']='李文察'; a['dynasty']='明'
        d['period']='ming'; d['dynasty']='明'; d['dynasty_basis']='據撰人李文察（明）'
        d['period_basis']='2026-12-04 隋唐精整改：撰人李察即明李文察（總目作者項「明李文察撰」；國史經籍志連列四書，皆《李氏樂書》）；原所稱「CBDB 174039 覆驗相符」誤，該號為唐人李察（卒723），已撤。'
        jio.addnote(d,f'{T} 隋唐精整二輪B：撰人 Entity 訂正為李文察（明），period→ming，原 CBDB 覆驗之說撤回，見 Entity {E1} ai_note。')
        bump(d); jio.save(p,d,f)
# 2 姓氏被當朝代：Entity 朝代訂正
fix=[('hiximznvowrh','柯立','唐柯立','民國','modern','總目「陳壽卿修;唐柯立纂」，民國志稿；責任者無朝代前綴，「唐」為姓'),
 ('hiximznvdo8f','王慧言','王慧言','民國','modern','總目「唐文治、王慧言纂」，民國二十四年鉛印本；「唐」為唐文治之姓'),
 ('hixicabcxc4b','高謨','唐高謨','清','qing','總目「清唐盛虞、唐高謨纂修」，清同治十二年木活字印本；「唐」為姓'),
 ('hiximznvowo0','紫麈','紫麈','清','qing','總目「清紫麈真人撰;清李守永删定」，著錄清刻本；原「隋」自機械傳播')]
for e,old,new,dyn,per,why in fix:
    p=P('Entity',e); d,f=jio.load(p)
    log.append(f'Entity {e} {old}\t朝代→{dyn}'+(f'，改名{new}' if new!=old else '')+f'\t{why}')
    if apply:
        if new!=old:
            d['primary_name']=new; d.setdefault('alt_names',[]).append({'name':old,'type':'異體','note':'總目責任者項切分前之寫法（姓氏被誤作朝代前綴）'})
        d['dynasty']=dyn; d['dynasty_basis']='據'+why; d['period']=per; d['period_basis']='據'+why
        jio.addnote(d,f'{T} 隋唐精整二輪B：朝代由「唐／隋」訂正為{dyn}。依據：{why}。'); bump(d); jio.save(p,d,f)
# 3 Work.authors 與 Entity 同步
sync={'d59fyq7r3dhc':[('hiximznvowrh','唐柯立','民國')],'d59fyq847cao':[('hiximznvdo8f','王慧言','民國')],
 'd59fy90513pd':[('hixicabcxc4b','唐高謨','清')],'d59fxyewiznk':[('hiximznvowo0','紫麈','清')],
 'd59fyr0qwxz5':[('hixicab8v8y2','唐光禕','清')],'d59fxwzmsruo':[('hixigi3pk7dl','王真','清')]}
for w,l in sync.items():
    p=P('Work',w); d,f=jio.load(p); ch=False
    for a in d.get('authors',[]):
        for e,nm,dy in l:
            if a.get('entity_id')==e and (a.get('dynasty')!=dy or a.get('name')!=nm): a['name']=nm; a['dynasty']=dy; ch=True
    log.append(f'Work {w}\tauthors 同步朝代／名\t同 Entity 訂正')
    if apply and ch: jio.addnote(d,f'{T} 隋唐精整二輪B：authors 之名與朝代同步 Entity 訂正（姓氏被誤作朝代）。'); bump(d); jio.save(p,d,f)
if apply: open('.claude/qa/suitang-jingzheng/作者改-清单-二轮B.tsv','w',encoding='utf-8').write('\n'.join(log)+'\n')
print('\n'.join(log))
