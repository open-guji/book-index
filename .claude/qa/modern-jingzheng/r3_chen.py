# -*- coding: utf-8 -*-
"""民國三輪（2026-12-07）：陳朝代待核 11 條中證據硬者。總目 author_info 作「陳X」或「陳Y、X」，X 之 dynasty「陳」為姓氏被切／鄰名傳播，刪之。
籟紀（總目作「陳陳叔齊撰」，無法判姓或朝代）不動。python3 r3_chen.py dry|apply"""
import sys,os,glob
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'; T='2026-12-07'
W={'d59fyn5jp3b4':'鍾英','d59fyo9k9a80':'國棟','d59fy8xk0dtt':'景福','d59fykk66jgg':'壽昌','d59fypiozjlt':'顧視高','d59fxrd8yozl':'壽伯','d59fyo9m4phd':'萬心權','d59fynqfnrwg':'文慶','d59fyo9jmt4w':'魏松聲','d59fyrnswwe9':'文光'}
def bump(d):
    rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']=T
for i,nm in W.items():
    rel=glob.glob(f'Work/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]; d,fmt=jio.load(rel); n=0
    for a in d['authors']:
        if a['name']==nm and a.get('dynasty')=='陳': del a['dynasty']; n+=1
    assert n==1,(i,n)
    msg='撰人「%s」dynasty「陳」刪。依據：本條 indexed_by《中國古籍總目》著錄之責任者項「%s」，「陳」為姓氏（或鄰名之姓）被切作朝代。'%(nm,[s.get('author_info') for s in d['indexed_by'] if s.get('author_info')][0])
    a0=d['authors'][0]
    if d.get('dynasty')=='陳' and d.get('dynasty_basis')=='author_propagation' and a0['name']==nm:
        del d['dynasty']; del d['dynasty_basis']; msg+=' Work.dynasty「陳」由此傳播，一併刪。'
    jio.addnote(d,f'{T} 精整·民國三輪：'+msg); bump(d); print('WORK',i,d['title'],msg[-30:])
    if apply: jio.save(rel,d,fmt)
for eid,nm,old in [('hixigi3gtk81','鍾英','陳'),('hixigi3gtk7o','壽伯','陳'),('hixigi3gtk7n','國棟','梁')]:
    rel=glob.glob(f'Entity/{eid[-3]}/{eid[-2]}/{eid[-1]}/{eid}-*.json')[0]; d,fmt=jio.load(rel)
    assert d['primary_name']==nm and d.get('dynasty')==old,(eid,d.get('dynasty'))
    del d['dynasty']; d.pop('dynasty_basis',None)
    jio.addnote(d,f'{T} 精整·民國三輪：dynasty「{old}」刪。依據：所繫 Work 之總目責任者項作「陳{nm}」，「陳」為姓氏而非朝代（本條名為去姓之名）；朝代待人物線核。'); bump(d); print('ENT',eid,nm)
    if apply: jio.save(rel,d,fmt)
