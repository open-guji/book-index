"""清集部線余項：period 由 qing 改 ming（跨明清人物取其主要生活時代；證據足者）。
python3 fix_period2.py dry|apply  （從 book-index 根目錄執行）"""
import glob,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
MODE=sys.argv[1]; DAY='2026-12-06'
# (wid, 主撰人姓名, basis, note, 是否調序)
FIX=[
('d59f6ernmadf','邢昉','據主撰人邢昉（1590–1653）主要生活於明；總目著錄「明邢昉撰」','邢昉（1590–1653，高淳人，諸生，入清不仕），五十四歲前在明、後九年入清，為明遺民；《中國古籍總目》著錄「明邢昉撰」，section 為「明代之屬」。實體 hixhgyrw4xo8 沿 CBDB c_dy=20 記清，本條取其主要生活時代，period 改 ming，未動實體。',False),
('d59fxyum4tmq','邢昉','據主撰人邢昉（1590–1653）主要生活於明；總目著錄「明邢昉撰;清陳允衡選」','邢昉（1590–1653）為明遺民，五十四歲前在明；《中國古籍總目》著錄「明邢昉撰;清陳允衡選」，主體為明人集，清人僅選編。period 改 ming，未動實體。',False),
('d59fssnrlts2','汪汝謙','據主撰人汪汝謙（1577–1655）主要生活於明；《四庫總目》提要作「明汪汝謙撰」','汪汝謙（1577–1655）六十八歲前在明；《欽定四庫全書總目》《四庫全書總目》提要皆作「明汪汝謙撰」，《中國古籍總目》作「清」係以其卒於順治而記。取其主要生活時代，period 改 ming，未動實體。',False),
('d59f2nn93r41','談遷','據主撰人談遷（1594–1657）主要生活於明；總目著錄「明談遷撰」','談遷（1594–1657）五十一歲前在明，入清以續修《國榷》著名；《中國古籍總目》著錄「明談遷撰」，section 為「明代之屬」。取其主要生活時代，period 改 ming，未動實體。',False),
('d59f2nuqhjwg','費經虞','據主撰人費經虞（1599–1671）主要生活於明；《四庫總目》提要作「明費經虞撰」','費經虞（1599–1671）四十五歲前在明，崇禎間舉人、官昆明知縣；《欽定四庫全書總目》《四庫全書總目》提要皆作「明費經虞撰」，子費密（清）僅增補。實體 hixhd2h9bdlq 記「明末清初」。取主撰人主要生活時代，period 改 ming。',False),
('d59fyf9q61vk','楊繼盛','據主撰人楊繼盛（1516–1555）為明人；總目著錄「明楊繼盛撰;（表忠記）清胡鳳丹撰」','總目著錄「明楊繼盛撰;（表忠記）清胡鳳丹撰」，主體為明人集，清人胡鳳丹僅附《表忠記》；原 authors[0] 為附編者致 period 誤取清。調整撰人次序為主撰人楊繼盛在先，period 改 ming。',True),
('d59fsfz91ds2','呂維祺','據主撰人呂維祺（1587–1641）為明人；總目著錄「明呂維祺撰;清張鼎延撰;清施化遠等編」','總目著錄「明呂維祺撰;（新安定變全城記）清張鼎延撰;（明德先生年譜）清施化遠等編」，主體為明人文集，清人為附錄作者與編者；原 authors[0] 為附錄作者致 period 誤取清。調整撰人次序為主撰人呂維祺在先，period 改 ming。',True),
('d59fs7dqmbd2','屠爌','據主撰人屠爌為明人；總目著錄「明屠爌撰;（附）清屠逵撰」','總目著錄「明屠爌撰;（附）清屠逵撰」，主體為明人詩集，清人屠逵為附；原 authors[0] 為附作者致 period 誤取清。調整撰人次序為主撰人屠爌在先，period 改 ming。',True),
]
for wid,main,basis,note,reorder in FIX:
    rel=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]; d,fmt=jio.load(rel)
    print(MODE,wid,d['title'],d.get('period'),'->ming',main)
    if MODE!='apply': continue
    au=d['authors']
    if reorder:
        i=[a['name'] for a in au].index(main); au.insert(0,au.pop(i))
    for a in au:
        if a['name']==main: a['dynasty']='明'
    d['dynasty']='明'; d['dynasty_basis']='author_propagation'; d['period']='ming'; d['period_basis']=basis
    jio.addnote(d,'2026-12-06 清集部精整余項：period 由 qing 改 ming。'+note)
    rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']=DAY
    jio.save(rel,d,fmt)
