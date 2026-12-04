import sys,subprocess,os
sys.path.insert(0,'.claude/qa'); import jio
files=[f for f in subprocess.run(['git','-c','core.quotepath=off','ls-files','-z','Work'],capture_output=True).stdout.decode().split('\0') if f]
fp={os.path.basename(f).split('-')[0]:f for f in files}
N='2026-12-04 宋线二轮余项：'
# 周優人曲辭：崇文總目載「周吏部侍郎趙上交、翰林學士李昉、諫議大夫劉濤、司勲郎中馮古纂録」
rel=fp['d59f2hgol7gg']; d,fmt=jio.load(rel)
assert [a['name'] for a in d['authors']]==['趙上交']
b='《崇文總目》本條載「周吏部侍郎趙上交、翰林學士李昉、諫議大夫劉濤、司勲郎中馮古纂録燕樂優人曲詞」。'
for n,e,dy in [('李昉','hixhd2h9bho1','北宋'),('劉濤','hixictm7ssgq','北宋'),('馮古','hixhd2h9bjg8','後周')]:
    d['authors'].append({'name':n,'role':'撰','dynasty':dy,'entity_id':e,'name_basis':N+b})
jio.addnote(d,N+'補合纂者李昉、劉濤、馮古（庫中均有同名且時代相容之 Entity，無需新建）。'+b+'書題「周優人曲辭」、撰者皆題「周」官，成書當在後周，period 仍取原值 song，是否改 five-dynasties 留斷代線核。')
jio.save(rel,d,fmt)
# 閑燕常談：直齋「董弅令升撰」
rel=fp['d59f2q9knm6a']; d,fmt=jio.load(rel); assert not d.get('authors')
d['authors']=[{'name':'董弅','role':'撰','dynasty':'趙宋','entity_id':'hixhd2h9bg69','name_basis':N+'《直齋書錄解題》本條「董弅令升撰」；庫中董弅兩條重出，已併為 hixhd2h9bg69。'}]
jio.addnote(d,N+'補撰人董弅（《直齋書錄解題》本條「董弅令升撰」）。')
jio.save(rel,d,fmt)
# CBDB 姓名不符待核：CBDB 別名／字与库内名互证者，补异称
E2=subprocess.run(['git','-c','core.quotepath=off','ls-files','-z','Entity'],capture_output=True).stdout.decode().split('\0')
ep={os.path.basename(f).split('-')[0]:f for f in E2 if f}
for eid,nm,typ,cid,why in [('hixhd2h9bq2i','黃泳','本名',18987,'CBDB 黃泳之字為宗永、永平，與本條主名「宗永」及別名「永平」相合'),
                           ('hixicm3b2gkh','釋永牙','別名',53107,'CBDB 釋永牙之別名為釋夢英，與本條別名「釋夢英」相合'),
                           ('hixi8us1n2wr','林戆孫','本名',545282,'CBDB 林戆孫之字為達叟，與本條主名「達叟」相合')]:
    d,fmt=jio.load(ep[eid]); assert d['external_ids']['cbdb_id']==cid
    d.setdefault('alt_names',[]).append({'name':nm,'type':typ,'note':'CBDB %d 所記'%cid})
    jio.addnote(d,N+'CBDB 姓名不符核對：'+why+'，確為同人，補異稱「%s」。'%nm); jio.save(ep[eid],d,fmt)
