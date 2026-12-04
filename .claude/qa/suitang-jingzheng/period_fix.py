import json,sys,glob,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
F=[
('d59fyq7r3dhc','modern','民國','題名括注「[民國]」，總目撰人項「陳壽卿修;唐柯立纂」之「唐」為姓'),
('d59fyq847cao','modern','民國','題名括注「[民國]」，總目著錄民國二十四年鉛印本，撰人「唐文治、王慧言」之「唐」為姓'),
('d59fyr0qwxz5','qing','清','題名括注「[宣統]」，總目著錄清宣統二年纂抄本，撰人「唐光禕」之「唐」為姓'),
('d59fy90513pd','qing','清','總目作者項「清唐盛虞、唐高謨纂修」，著錄清同治十二年木活字印本，「唐」為姓'),
('d59fxwzmsruo','modern','民國','總目著錄民國間刻本，作者項「陳聲暨編;王真續編;葉長青補訂」皆近人，「王」「唐」之朝代為姓氏誤傳；年譜所譜陳石遺（陳衍）為民國人'),
('d59f28jtkhz7','ming','明','總目作者項「明李文察撰」，撰人李察即李文察（CBDB c_personid 174039），明人'),
('d59f28m9lf5s','ming','明','總目作者項「明李文察撰」，撰人李察即李文察（CBDB c_personid 174039），明人'),
('d59f6ehfwqh3','ming','明','總目作者項「明張杰修;明周祚纂;清周體觀增輯」，千頃堂書目著錄張杰遵化縣志，張杰為明人'),
('d59f28kogzr6','song','宋','總目作者項「宋張仲文撰」；原「唐」自撰人 Entity 朝代機械傳播'),
('d59fxyewiznk','qing','清','總目作者項「清紫麈真人撰;清李守永删定」，著錄清刻本；原「隋」自撰人 Entity 朝代機械傳播'),
]
apply=sys.argv[1]=='apply'
rows=['id\t題名\t原period\t新period\t依據']
for wid,per,dyn,why in F:
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d,fmt=jio.load(p); old=d.get('period'); rows.append(f"{wid}\t{d['title']}\t{old}\t{per}\t{why}")
    if old==per: print('SAME',wid); continue
    if apply:
        d['period']=per; d['period_basis']='2026-12-04 隋唐精整改：'+why+'；原據 authors[0].dynasty 之機械推導不可靠。'
        d['dynasty']=dyn; d['dynasty_basis']='據'+why
        d.pop('period_upper',None); d.pop('period_upper_basis',None)
        jio.addnote(d,f'2026-12-04 隋唐精整：period {old}→{per}。依據：{why}。撰人 Entity 朝代誤（姓氏或機械傳播）本輪不改，列第二輪作者考證。')
        rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']='2026-12-04'
        jio.save(p,d,fmt)
if apply: open('.claude/qa/suitang-jingzheng/period改-清单.tsv','w',encoding='utf-8').write('\n'.join(rows)+'\n')
print(len(F))
