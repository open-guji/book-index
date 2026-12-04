# 二輪 C 續：實體／撰人朝代錯配修正。python3 c2_fix.py dry|apply，從 book-index 根跑。證據見 C2-證據.tsv。
import sys,glob,json,os
sys.path.insert(0,'.claude/qa'); import jio,mintid
MODE=sys.argv[1]
DAY='2026-12-04'
def wpath(wid): return glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
def bump(d):
    p=d['revision'].split('.'); p[1]=str(int(p[1])+1); p[2]='0'; d['revision']='.'.join(p); d['revised_at']=DAY
def to_ming(d,basis):
    d['dynasty']='明'; d['dynasty_basis']='author_propagation'; d['period']='ming'; d['period_basis']=basis
def save(rel,d,fmt):
    print(MODE,rel)
    if MODE=='apply': jio.save(rel,d,fmt)
NEW={'朱英':'hixiz82n5ekg','周塤':'hixiz82n5ekh'}
# 新建兩位明代實體
def mk(name,eid,note,bid,title):
    e={"schema_version":1,"id":eid,"type":"entity","subtype":"people","primary_name":name,"dynasty":"明","dynasty_basis":"據《中國古籍總目》責任者著錄","period":"ming",
       "description":{"sources":[{"title":title,"source_bid":bid,"details":"book-index 該書首位責任者著錄："+name+"（撰）"}]},"ai_note":note,"revision":"1.0.0","revised_at":DAY}
    rel=f'Entity/{eid[-3]}/{eid[-2]}/{eid[-1]}/{eid}-{name}.json'
    print(MODE,'NEW',rel)
    if MODE=='apply':
        os.makedirs(os.path.dirname(rel),exist_ok=True); jio.save(rel,e,(2,'\n'))
mk('朱英',NEW['朱英'],'二輪C續（2026-12-04）新建：《認真子集》總目著錄「明朱英撰;（太保朱公年譜）明朱珣編」，《千頃堂書目》亦著錄「朱英認真子集」，書為明人集；原所掛清代「朱英」（hixhd2h9br0m）名下為光緒鄉試硃卷等清人之作，非同人，故另建。生平待補，未對接 CBDB。','d59f6ei5tfk4','《認真子集》')
mk('周塤',NEW['周塤'],'二輪C續（2026-12-04）新建：《周草庭集》總目著錄「明周塤撰;明俞憲輯」，版本為盛明百家詩本、臺灣國圖藏明隆慶間刊本，書為明人集；原所掛清代「周壎」（hixi5heau24f）名下為《陳忠潔公殉難錄》等清人之作，非同人，故另建。生平待補，未對接 CBDB。','d59fsixwgb9i','《周草庭集》')
# Work 側
def edit(wid,fn,note):
    rel=wpath(wid); d,fmt=jio.load(rel); fn(d); bump(d); jio.addnote(d,note); save(rel,d,fmt)
def f1(d):  # 天耳堂文集
    a=d['authors'][0]; a['name']='王傑'; a['dynasty']='明'; a['entity_id']='hiximznur73s'
    to_ming(d,'據總目著錄「明王傑撰」及 section「明代之屬」，撰人改掛明代「王傑」（hiximznur73s）')
edit('d59fseh0k004',f1,'二輪C續：總目著錄「明王傑撰」（集部/別集類/明代之屬），撰人原誤掛清代「王杰」（hixigi3pk7ba，名下為《餘生偶筆》《漱石軒詩集》清人之作），改為明代「王傑」並改 period=ming。同名明代「王傑」目前僅按名＋朝代聚合，未證同一人。')
def f2(d):  # 梅花詩
    a=d['authors'][0]; a['name']='沈宜修'; a['role']='撰'; a['dynasty']='明'
    to_ming(d,'據總目著錄「明沈宜修撰」，撰人實體沈宜修（hixi23ukyfwi）朝代為明')
edit('d59fxxcbgs1s',f2,'二輪C續：總目著錄「明沈宜修撰」被誤拆為撰人「沈宜」、責任方式「修撰」、朝代清；更正為撰人「沈宜修」、撰、明，period=ming（實體 hixi23ukyfwi 本為明）。')
def f3(d):  # 觀徵子
    a=d['authors'][0]; a['dynasty']='明'
    to_ming(d,'據總目著錄「明朱衮撰」，撰人實體朱袞（hixi8us1ybgy）朝代為明')
edit('d59fyh2xiqdc',f3,'二輪C續：總目著錄「明朱衮撰」，撰人實體朱袞（hixi8us1ybgy）本為明，Work 側撰人朝代誤作清；更正為明，period=ming。')
def f4(d):  # 認真子集
    a=d['authors'][0]; a['entity_id']=NEW['朱英']; a['dynasty']='明'
    to_ming(d,'據總目著錄「明朱英撰;明朱珣編」及千頃堂書目著錄，撰人改掛新建明代「朱英」')
edit('d59f6ei5tfk4',f4,'二輪C續：總目著錄「明朱英撰;（太保朱公年譜）明朱珣編」，千頃堂書目亦著錄，書為明人集；原掛清代「朱英」（hixhd2h9br0m）名下為光緒鄉試硃卷等，非同人，改掛新建明代朱英 %s，period=ming。'%NEW['朱英'])
def f5(d):  # 周草庭集
    a=d['authors'][0]; a['name']='周塤'; a['entity_id']=NEW['周塤']; a['dynasty']='明'
    to_ming(d,'據總目著錄「明周塤撰;明俞憲輯」、盛明百家詩本，撰人改掛新建明代「周塤」')
edit('d59fsixwgb9i',f5,'二輪C續：總目著錄「明周塤撰;明俞憲輯」，版本為盛明百家詩本（臺灣國圖藏明隆慶間刊本），原掛清代「周壎」（hixi5heau24f，名下為《陳忠潔公殉難錄》清人之作）非同人，改掛新建明代周塤 %s，period=ming。'%NEW['周塤'])
