import json,re,glob,collections
rows=[]
for f in glob.glob(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'raw','adv_*.json')):
    rows+=json.load(open(f))['rows']
seen=set(); R=[]
for r in rows:
    m=re.match(r'(\d{6}-\d{4}-\d{7}) (.*)',r)
    if not m or m.group(1) in seen: continue
    seen.add(m.group(1)); R.append((m.group(1),m.group(2)))
INST=r'(?:圖書館|博物館|博物院|圖書|大學|學院|書館|研究所|文庫|研究院|館|書局|學校|書院)$'
def parse(pid,rest):
    i=rest.find('三國志'); j=rest.rfind(' ',0,i); callno=rest[:j].strip() if j>0 else ''
    body=rest[j+1:] if j>0 else rest
    m=re.search(r'^(.*?) (\d+)[册冊]\s*(.*)$',body)
    if not m: return None
    head,vol,after=m.groups()
    toks=after.split(' '); k=None
    for n,t in enumerate(toks):
        if re.search(INST,t) and not re.search(r'行|字|口|邊|魚尾',t): k=n;break
    if k is None: return None
    ed=re.split(r'(?:撰|注|註|評閱|評|校正|集注|校)\s',head)[-1]
    return dict(pid=pid,callno=callno,title=head,edition=ed.strip(),vol=vol,inst=toks[k],notes=' '.join(toks[k+1:]),fmt=' '.join(toks[:k]))
P=[x for x in (parse(*r) for r in R) if x and '三國志' in x['title'] and '演義' not in x['title'] and '通俗' not in x['title']]
if __name__=='__main__':
    print(len(R),len(P))
    print(collections.Counter(x['edition'][:14] for x in P).most_common(60))
