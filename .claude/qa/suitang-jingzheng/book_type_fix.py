import json,sys,glob,os,re
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
mine={r['id'] for r in json.load(open('/tmp/sw/mine.json'))}
def kind(e):
    if '書鈔本' in e: return None
    for k,t in [('影印','影印本'),('景印','影印本'),('石印','石印本'),('油印','油印本'),('鉛印','鉛印本'),('活字','活字本'),('刻本','刻本'),('抄本','抄本'),('鈔本','抄本'),('寫本','抄本')]:
        if k in e: return t
apply=sys.argv[1]=='apply'; rows=['id\twork_id\tedition\t新edition_type\t依據']; n=0
for f in glob.glob('Book/*/*/*/*.json'):
    d,fmt=jio.load(f)
    if d.get('work_id') in mine and not d.get('merged_into') and not d.get('edition_type') and d.get('edition'):
        t=kind(d['edition'])
        if not t: continue
        rows.append(f"{d['id']}\t{d['work_id']}\t{d['edition']}\t{t}\t版本名含字樣，依 schema/book.md §二 詞表歸類"); n+=1
        if apply:
            d['edition_type']=t
            jio.addnote(d,f"2026-12-04 隋唐精整二輪D：edition_type 補「{t}」，依版本名「{d['edition']}」字樣。")
            rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']='2026-12-04'
            jio.save(f,d,fmt)
if apply: open('.claude/qa/suitang-jingzheng/版本考證-二輪D-edition_type補.tsv','w',encoding='utf-8').write('\n'.join(rows)+'\n')
print(n)
