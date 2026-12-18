import re,html,base64,json,time,urllib.request,urllib.parse,sys
BASE='http://gjpc.nlc.cn/xlsworkbench/publish'
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=90).read().decode('utf-8','ignore')
        except Exception as e: time.sleep(3)
    return ''
def parse(t):
    t=re.sub(r'<script.*?</script>','',t,flags=re.S); t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
    t2=re.split(r'\s[«©]',t)[0]; parts=re.split(r'(?=\d{6}-\d{4}-\d{7} )',t2)[1:]
    return t,[p.strip() for p in parts]
def query(conds,maxp=5):
    ps=[{'conditionValue':'YU','queryValue':v,'queryConditionField':f} for f,v in conds]
    q='%s?advancedConditionString=%s&orderProperty=PU_CHA_BIAN_HAO&orderWay=asc'%(BASE,urllib.parse.quote(json.dumps(ps,ensure_ascii=False)))
    t,rows=parse(get(q)); m=re.search(r'共檢索出 (\d+)',t); n=int(m.group(1)) if m else -1
    for p in range(2,min((n+9)//10,maxp)+1):
        rows+=parse(get(q+'&'+base64.b64encode(('page=%d'%p).encode()).decode()))[1]
    return n,rows
if __name__=='__main__':
    kw=sys.argv[1]; n,r=query([('TIMING','三國志'),('BANBEN',kw)],maxp=8); json.dump({'kw':kw,'n':n,'rows':r},open('adv_%s.json'%kw,'w'),ensure_ascii=False); print(kw,n,len(r),flush=True)
