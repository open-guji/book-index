"""秦漢精整：千頃堂書目唯一著錄源之 21 條，period 由 qin-han 改 ming。
用法：python3 fix_period_qiantang.py dry|apply ids.json
依據：唯一著錄源《千頃堂書目》為明代著述目；period_upper 已為 qing；現 period 係由同名撰人 Entity（漢人）傳播而來，
而著錄小注（字、籍貫、進士舉人）、題名（趙州志、中部縣志、南詔稿、李忠毅公年譜）與《古今彙說》叢書皆指明人。具體撰人待考，Entity 不動。"""
import json,sys,glob,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'; rows=[]
for p in json.load(open(sys.argv[2])):
    d,fmt=jio.load(p); old=d['period']
    assert old=='qin-han' and {e.get('source') for e in d['indexed_by']}=={'千頃堂書目'}
    new={}
    for k,v in d.items():
        new[k]=v
    new['period']='ming'
    new['period_basis']='2026-12-04 秦漢精整改：唯一著錄源《千頃堂書目》為明代著述目，著錄小注／題名／所屬叢書皆指明人；原據同名撰人 Entity 傳播為 qin-han，與著錄不合。具體撰人與生卒待考（Entity 不動，留作者考證線）。'
    jio.addnote(new,'2026-12-04 秦漢精整：period 由 qin-han 改 ming，據唯一著錄源《千頃堂書目》（明代著述目，period_upper 為 qing）及著錄小注；撰人 Entity 疑為同名漢人誤配，待核（不改 authors）。')
    rv=(d.get('revision') or '1.0.0').split('.'); new['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); new['revised_at']='2026-12-04'
    rows.append((d['id'],d['title'],d['authors'][0]['name'],old,'ming'))
    if apply: jio.save(p,new,fmt)
open('/tmp/w/period_fix.tsv','w').write('id\t题名\t撰人\t原period\t新period\n'+'\n'.join('\t'.join(r) for r in rows)+'\n')
print(len(rows))
