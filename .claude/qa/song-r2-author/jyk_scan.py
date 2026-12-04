import pickle,collections,re,csv
works=pickle.load(open('/tmp/claude-0/s/works.pkl','rb'))
idx=pickle.load(open('/tmp/claude-0/s/allpeople.pkl','rb'))
by=collections.defaultdict(list)
for i,e in idx.items(): by[e['primary_name']].append(e)
SONGP={'song','liao-jin-yuan','five-dynasties','sui-tang'}
rows=[]
for f,w in works:
    if w.get('authors'): continue
    srcs=w.get('indexed_by') or []
    for s in srcs:
        if s['source']!='經義考': continue
        m=re.search(r'[（(]([^）)]{2,6})[）)]\s*$',str(s.get('title_info') or ''))
        if not m: continue
        nm=m.group(1)
        summ=str(s.get('summary') or '')
        m2=re.match(r'(宋志|通志|通考|[一-鿿]{1,4}志)([一二三四五六七八九十百]+)卷',summ)
        ref=m2.group(1) if m2 else ''
        n=m2.group(2) if m2 else ''
        # 其他志书卷数
        others=[(x['source'],str(x.get('juan_count') or '')) for x in srcs if x['source']!='經義考']
        ents=by.get(nm,[])
        cand=[e for e in ents if (e.get('period') in SONGP or e.get('period') is None)]
        rows.append((w['id'],w['title'],nm,ref,n,len(ents),len(cand),cand[0]['id'] if len(cand)==1 else '',summ[:60].replace('\n',' '),'|'.join(x['source'] for x in srcs)))
print(len(rows))
c=collections.Counter((r[3]!='' ,r[6]) for r in rows); print(c)
csv.writer(open('/tmp/claude-0/s/jyk.tsv','w'),delimiter='\t').writerows(rows)
for r in rows[:5]: print(r)
