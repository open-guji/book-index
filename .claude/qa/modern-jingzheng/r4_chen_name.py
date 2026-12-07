# -*- coding: utf-8 -*-
"""民國四輪（2026-12-07）：#3392 刪「陳」朝代後，撰人名仍缺姓。總目責任者項作「陳X」者補全為「陳X」（Work.authors 及僅該人使用之 Entity）。
不動：顧視高（總目「陳榮昌、顧視高」，姓顧）、萬心權（「陳石、萬心權」）、魏松聲（「陳全三、魏松聲」）、籟紀叔齊（總目「陳陳叔齊」不明）。
另：#3392 所涉 22 條 Work 之 description.sources「補晋書藝文志」對齊 indexed_by 作「補晉書藝文志」。python3 r4_chen_name.py dry|apply"""
import sys,os,glob,subprocess
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'; T='2026-12-07'
W={'d59fyn5jp3b4':'鍾英','d59fyo9k9a80':'國棟','d59fy8xk0dtt':'景福','d59fykk66jgg':'壽昌','d59fxrd8yozl':'壽伯','d59fynqfnrwg':'文慶','d59fyrnswwe9':'文光'}
E={'hixigi3gtk81':'鍾英','hixigi3gtk7o':'壽伯','hixigi3gtk7n':'國棟'}
def bump(d):
    rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']=T
for i,nm in W.items():
    rel=glob.glob(f'Work/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]; d,fmt=jio.load(rel)
    ai=[s.get('author_info') for s in d['indexed_by'] if s.get('author_info')][0]; assert ('陳'+nm) in ai,(i,ai)
    n=0
    for a in d['authors']:
        if a['name']==nm: a['name']='陳'+nm; n+=1
    assert n==1,(i,n)
    jio.addnote(d,f'{T} 精整·民國四輪：撰人名「{nm}」補姓作「陳{nm}」。依據：indexed_by《中國古籍總目》責任者項「{ai}」；承 #3392 刪誤標朝代「陳」後名仍缺姓。'); bump(d)
    print('WORK',i,nm); 
    if apply: jio.save(rel,d,fmt)
for eid,nm in E.items():
    rel=glob.glob(f'Entity/{eid[-3]}/{eid[-2]}/{eid[-1]}/{eid}-*.json')[0]; d,fmt=jio.load(rel); assert d['primary_name']==nm
    d['primary_name']='陳'+nm; jio.addnote(d,f'{T} 精整·民國四輪：primary_name「{nm}」補姓作「陳{nm}」（所繫 Work 總目責任者項作「陳{nm}」，本實體僅該 Work 使用）。'); bump(d)
    new=rel.replace('-'+nm+'.json','-陳'+nm+'.json'); print('ENT',eid,new)
    if apply: jio.save(rel,d,fmt); subprocess.run(['git','mv',rel,new],check=True)
# sources 異體字
chg=subprocess.run(['git','-c','core.quotepath=off','show','d2949392503','--name-only','--format='],capture_output=True,text=True).stdout.split('\n')
for rel in [f for f in chg if f.startswith('Work/')]:
    d,fmt=jio.load(rel); s=(d.get('description') or {}).get('sources') if isinstance(d.get('description'),dict) else None
    if not isinstance(s,list) or '補晋書藝文志' not in s: continue
    d['description']['sources']=['補晉書藝文志' if x=='補晋書藝文志' else x for x in s]
    jio.addnote(d,f'{T} 精整·民國四輪：description.sources「補晋書藝文志」對齊 indexed_by 作「補晉書藝文志」。'); bump(d); print('SRC',rel)
    if apply: jio.save(rel,d,fmt)
