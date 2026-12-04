# 二輪 C：無實體撰人掛既有唯一同名人物（逐條證據見 C-掛接證據.tsv）。python3 c_link.py dry|apply，從 book-index 根跑。
import sys,glob,json
sys.path.insert(0,'.claude/qa'); import jio
MODE=sys.argv[1]
# (work_id, 撰人名, entity_id, 證據)
L=[('元好問', 'd59f2mujl0jk', 'hixhd2h9bf15'), ('吳翌鳳', 'd59f2myt5rsy', 'hixhd2h9bd8q'), ('錢曾', 'd59fxxc2ewap', 'hixhd2h9bcx8'), ('劉知幾', 'd59f2merh3wg', 'hixhd2h9bhdp'), ('金榮', 'd59f2n1th4ao', 'hixhd2h9bdc7')]
ok=0
for name,wid,eid in L:
    if True:
        title=''
        rel=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
        d,fmt=jio.load(rel)
        hit=[a for a in d['authors'] if a.get('name')==name and not a.get('entity_id')]
        assert len(hit)==1,(wid,name)
        hit[0]['entity_id']=eid
        parts=d['revision'].split('.'); parts[1]=str(int(parts[1])+1); parts[2]='0'; d['revision']='.'.join(parts)
        d['revised_at']='2026-12-04'
        jio.addnote(d,f'二輪C：撰人「{name}」原無 entity_id，掛既有唯一同名人物 {eid}（朝代相合，其名下另有著錄互證）。')
        print(MODE,wid,title,name,eid)
        if MODE=='apply': jio.save(rel,d,fmt)
        ok+=1
print(ok)
