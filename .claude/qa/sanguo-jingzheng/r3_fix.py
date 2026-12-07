# -*- coding: utf-8 -*-
"""三國精整三輪（2026-12-07）：待核-period与作者 中證據硬者落庫 + 王凌／王朗生卒。python3 r3_fix.py dry|apply"""
import sys,os,glob
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'; T='2026-12-07'
def bump(d):
    rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']=T
def wf(i): return glob.glob(f'Work/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]
def ef(i): return glob.glob(f'Entity/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]
def edit_work(i,fn,note):
    rel=wf(i); d,fmt=jio.load(rel); fn(d); jio.addnote(d,f'{T} 三國精整三輪：'+note); bump(d)
    print('WORK',i,d['title'])
    if apply: jio.save(rel,d,fmt)
# 1 畫贊：隋志注「魏陳思王贊」，補撰人曹植（贊）
def f1(d):
    d['authors'].append({'name':'曹植','role':'贊','dynasty':'三國','entity_id':'hixhd2h9bf9i','name_basis':'《隋書經籍志》注「漢明帝殿閣畫，魏陳思王贊」；陳思王即曹植'})
    d['period_basis']='《隋書經籍志》注「漢明帝殿閣畫，魏陳思王贊」：書成於曹植作贊之世，故三國；原據曹植 Entity 傳播，今改據隋志原注。'
edit_work('d59f2qadoow0',f1,'authors 補曹植（贊）。依據：隋志注「魏陳思王贊」，舊唐志題漢明帝乃就殿閣畫而言；description 已載此意。')
# 2 詩格：託名魏文帝，陳振孫謂出沈約後
def f2(d):
    d.pop('period',None); d.pop('period_basis',None)
edit_work('d59f2q6e3im8',f2,'period three-kingdoms→闕載。依據：《直齋書錄解題》「題魏文帝，而所述詩或在沈約後，其為假託明矣」；魏文帝為託名，不以其代為本書之代（standards 一·1／6），而書之實際成書年代無明文可繫，故闕載；period_upper=song 仍留。')
# 3 月波洞中記：四庫提要斥赤烏序為依託；晁公武云唐任逍遙
def f3(d):
    for k in ('period','period_basis','dynasty','dynasty_basis'): d.pop(k,None)
edit_work('d59f2q1ncq2p',f3,'period three-kingdoms／dynasty 吳→闕載。依據：本條 indexed_by《欽定四庫全書總目》提要云序末題「赤烏二十年」而「赤烏紀號盡十三年」，序稱鐘呂二真人亦與三國不合，「明為不學之徒依託附會」；《郡齋讀書志》則云「唐任逍遙得之於太白山月波洞石壁上」。原 period 由撰人「任遘還」之 Entity 朝代傳播而來，無據；成書年代無明文，period_upper=song 仍留。撰人 Entity 任遘還（hixhd2h9boqo）朝代「吳」同無佐證，歸實體線覈。')
# 4 周易注疏：總目著錄孔穎達疏
def f4(d):
    for a in d['authors']:
        if a['name']=='魏王弼': a['role']='注'
    d['authors'].append({'name':'孔穎達','role':'疏','dynasty':'唐','entity_id':'hixhd2h9bnqd','name_basis':'《中國古籍總目》著錄「三國魏王弼、晉韓康伯注;唐孔穎達疏」「唐陸德明音義;唐孔穎達疏;（畧例）魏王弼撰」'})
    d['period']='sui-tang'
    d['period_basis']='注疏本從疏者之世（standards 一·5）：本條 indexed_by《中國古籍總目》著錄「唐孔穎達疏」，題《周易注疏》即王弼韓康伯注合孔穎達疏之本；原 three-kingdoms 為經義考鄰條內插，與題名相斥。同書《周易正義》d59f28kra4n7 亦作 sui-tang。'
edit_work('d59f2q9eevpc',f4,'period three-kingdoms→sui-tang，authors 補孔穎達（疏），王弼 role 撰→注。依據：總目著錄「唐孔穎達疏」，題名「注疏」。')
# 5 王凌、王朗生卒（Wikidata 另有帶生卒之主條，原繫 wikidata_id 為 CBDB P497 對應之空殼條，不動）
def edit_ent(i,b,dth,q,note):
    rel=ef(i); d,fmt=jio.load(rel)
    if 'dates' in d: print('HAS dates',i); return
    d['dates']={'birth':b,'death':dth,'basis':f'維基數據 {q}（P569／P570）；同名帶生卒者唯一，且與《三國志》本傳相合'}
    jio.addnote(d,f'{T} 三國精整三輪：補生{b}、卒{dth}。'+note); bump(d)
    print('ENT',i,d['primary_name'])
    if apply: jio.save(rel,d,fmt)
edit_ent('hixhd2h9bn9o',172,251,'Q706628','本條 external_ids.wikidata_id（Q65811365）為經 CBDB P497 反查之無生卒空殼條，與 Q706628 疑為 Wikidata 內重複條目，未改 wikidata_id（兩者皆指太原王凌，嘉平三年卒與《三國志》王凌傳合）。')
edit_ent('hixhd2h9bne5',152,228,'Q701350','本條 external_ids.wikidata_id（Q45601857）為 CBDB P497 對應之無生卒空殼條，與 Q701350 疑為 Wikidata 內重複，未改 wikidata_id（太和二年卒與《三國志》王朗傳合）。')
