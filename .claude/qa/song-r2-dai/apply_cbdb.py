import sys,subprocess,os,json
sys.path.insert(0,'.claude/qa'); import jio
files=subprocess.run(['git','ls-files','-z','Entity'],capture_output=True).stdout.decode().split('\0')
fp={os.path.basename(f).split('-')[0]:f for f in files if f}
byname={}
for f in files:
    if f and '/hix' in f:
        i=os.path.basename(f).split('-')[0]; byname.setdefault(i,f)
def byfile(substr):
    r=[f for f in files if f and substr in f]; assert len(r)==1,(substr,r); return r[0]
NOTE='2026-12-04 宋线二轮·CBDB 原始数据复核：'
def edit(rel,fn,note):
    d,fmt=jio.load(rel); fn(d); jio.addnote(d,NOTE+note); d['revised_at']='2026-12-04'; jio.save(rel,d,fmt)
# 1 生卒
for cid,fid,yb,yd in [(1872,'hixhd2h9bs74',1097,1169),(3200,'hixhd2h9bebi',1140,1196),(25587,'hixhd2h9boaw',1137,1200),(52081,'hixhd2h9bp1f',1110,1175),(52748,'hixhd2h9buqq',1242,1293)]:
    rel=fp[fid]
    def f(d,yb=yb,yd=yd,cid=cid):
        assert d['external_ids']['cbdb_id']==cid and not (d.get('dates') or {}).get('birth')
        dt=d.setdefault('dates',{}); dt['birth']=yb; dt['death']=yd
        dt['basis']=(dt['basis']+'；' if dt.get('basis') else '')+'CBDB %d 生卒年'%cid
    edit(rel,f,'補生卒 %d–%d（CBDB %d，姓名一致，朝代相容）。'%(yb,yd,cid))
# 2 字
for fid,nm,al,cid in [('hixhd2h9bnoy','王日休','虛中',38129),('hixi8u5u8ba6','張公庠','元善',47025),('hixhd2h9bumn','馮大受','咸甫',131134),('hixicld4dst9','朱元龍','景雲',16527),('hixicld4dsts','牟益','德新',39807),('hixhiigmjta8','曹冠','宗元',45551)]:
    def f(d,al=al,cid=cid,nm=nm):
        assert d['primary_name']==nm and d['external_ids']['cbdb_id']==cid
        d.setdefault('alt_names',[]).append({'name':al,'type':'字'})
    edit(fp[fid],f,'補字「%s」（CBDB %d 別名，姓名一致）。'%(al,cid))
# 3 籍贯
def f(d):
    assert d['primary_name']=='姚媯俞' and not d.get('native_place')
    d['native_place']='長洲'; d['native_place_basis']='CBDB 566522 index_addr（2026-12-04 宋线二轮）'
edit(fp['hixhgyrw4vgi'],f,'補籍貫「長洲」（CBDB 566522 index_addr，姓名一致）。')
# 4 吳居厚 误挂 CBDB
def f(d):
    assert d['external_ids']['cbdb_id']==41082
    del d['external_ids']['cbdb_id']; d['suppressed_fields']=['cbdb_id']
    m=d.get('external_ids_meta') or {}
    for k in ('cbdb_match','cbdb_source'): m.pop(k,None)
    if not m: d.pop('external_ids_meta',None)
    else: d['external_ids_meta']=m
edit(fp['hixhindibthd'],f,'撤銷誤配 cbdb_id=41082：CBDB 該號為李如岡（籍濟南府），與本條吳居厚（洪州人，1035–1113，Wikidata Q10919455）姓名、籍貫皆不合，原配為 auto_v2 name+period 機配無名字命中。')
