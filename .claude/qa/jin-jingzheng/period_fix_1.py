# -*- coding: utf-8 -*-
"""period 明確誤入 jin 者改正（總負責人口徑：證據確鑿者單獨 PR，附清單，ai_note 記依據）。python3 period_fix_1.py dry|apply"""
import sys,glob,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'
FIX=[
 ('d59f27witude','song',None,'據《直齋書錄解題》「熙寧中知湖州孫氏集，而不著名。以其時考之，孫覺莘老也」（《文獻通考》引陳氏說同），本條全部著錄皆見於宋人書目（《宋史藝文志》《直齋書錄解題》《文獻通考》），書成於北宋熙寧以後，非晉人之書。authors 之「孫氏」所繫 entity（東晉）當為誤繫，Entity 本輪不改，留第二輪作者考證線。'),
 ('d59fybd8fzsw','nanbeichao','南朝宋','據《文獻通考》引陳氏說「宋武康令吳興沈懷遠撰」，《通志·藝文略》署「宋沈懷遠」，懷遠為劉宋人（懷文之弟，見《宋書》）。authors 之 entity 朝代作「晉」當為誤傳，Entity 本輪不改，留第二輪作者考證線。'),
]
rows=[]
for wid,per,dyn,why in FIX:
    p=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]; d,fmt=jio.load(p)
    rows.append((wid,d['title'],d['period'],per))
    if apply:
        new=dict(d); new['period']=per
        new['period_basis']='2026-12-04 晉精整改：'+why
        if dyn and new.get('dynasty'): new['dynasty']=dyn; new['dynasty_basis']='2026-12-04 晉精整改：據撰人實為劉宋人。'
        jio.addnote(new,'2026-12-04 晉精整：period 由 jin 改為 %s。%s'%(per,why))
        rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']='2026-12-04'
        jio.save(p,new,fmt)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'period改正清单.tsv'),'w',encoding='utf-8').write('id\t题名\t原period\t新period\n'+''.join('\t'.join(r)+'\n' for r in rows))
print(len(rows))
