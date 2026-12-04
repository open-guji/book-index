import sys,subprocess,os,json
sys.path.insert(0,'.claude/qa'); import jio
files=subprocess.run(['git','ls-files','-z','Work'],capture_output=True).stdout.decode().split('\0')
fp={os.path.basename(f).split('-')[0]:f for f in files if f}
NOTE='2026-12-04 宋线二轮待核表处理：'
def ed(i,fn,note):
    d,fmt=jio.load(fp[i]); fn(d); jio.addnote(d,NOTE+note); d['revision']='1.1.0' if d.get('revision','1.0.0').startswith('1.0') else d['revision']; d['revised_at']='2026-12-04'; jio.save(fp[i],d,fmt)
def f1(d):
    a=d['authors'][0]; assert a['name']=='晁公邁' and a['dynasty']=='北宋'; a['dynasty']='南宋'
ed('d59f2hh6oyyp',f1,'晁公邁自序在紹興七年（《直齋書錄解題》），庫內 Entity 亦作南宋，authors[0].dynasty 北宋改南宋；period 仍 song。')
def f2(d):
    a=d['authors'][0]; assert a['name']=='李淑' and a['dynasty']=='魏'; a['dynasty']='北宋'
ed('d59f2ofnea6b',f2,'李淑（1002-1059）宋人，本條著錄皆宋世之目，庫內 Entity 作北宋，authors[0].dynasty「魏」係誤值，改北宋。')
def f3(d):
    a=d['authors']; assert [x['name'] for x in a]==['齊碩','陳耆卿']; d['authors']=[a[1],a[0]]
ed('d59fyodgq2o1',f3,'《宋史藝文志》《直齋書錄解題》《文獻通考經籍考》皆只題陳耆卿撰（宋志注陳耆卿序），無一提齊碩；齊碩（修）次序移後，陳耆卿（纂）居首。')
