"""秦漢二輪·作者考證：千頃堂 21 條撰人誤掛同名漢人 Entity，摘除 entity_id，author.dynasty 標「明」。
用法：python3 unlink_qiantang_authors.py dry|apply  （id 取自 period改正-千頃堂21條.tsv）
不新建 Entity：撰人生平無獨立證據，按「無證不建」；留 ai_note 待核。"""
import sys,os,glob
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'
here=os.path.dirname(os.path.abspath(__file__))
ids=[l.split('\t')[0] for l in open(os.path.join(here,'period改正-千頃堂21條.tsv'),encoding='utf8')][1:]
n=0
for i in ids:
    p=glob.glob(f'Work/*/*/*/{i}-*.json')[0]
    d,fmt=jio.load(p)
    assert d['period']=='ming'
    old=[a.get('entity_id') for a in d['authors']]
    for a in d['authors']:
        a.pop('entity_id',None); a['dynasty']='明'
    jio.addnote(d,'2026-12-04 秦漢二輪·作者考證：撰人原誤掛同名漢人 Entity（%s），據唯一著錄源《千頃堂書目》為明人，已摘除 entity_id、author.dynasty 標明；本人生平無獨立證據，未新建 Entity，待核。'%'、'.join(map(str,old)))
    rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']='2026-12-04'
    n+=1
    if apply: jio.save(p,d,fmt)
print(n)
