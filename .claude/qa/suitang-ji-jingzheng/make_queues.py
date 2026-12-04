"""圈分母并出基线与队列（隋唐 period=sui-tang，非 article/poem/fu/chapter）。
线6 分界：总目 section 以「集部」开头→集；「子部/釋家類」「子部/道家類」→释道；
无总目 section 者：来源含佛典目录（開元釋教錄等）→释；section 字含別集／總集／文史／詩文評／楚辭／詩集等→集?；含釋／道書／神仙／外丹等→释道?
未入线者：叢書部（归丛书线）、总目其他部（归线5）、无 section 且无法按来源判别（nosec，另列）。
用法（book-index 根目录）：python3 .claude/qa/suitang-ji-jingzheng/make_queues.py <输出目录>
"""
import json,subprocess,re,sys,collections,os
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
ids=[p for p in subprocess.run(['rg','-l','"period": "sui-tang"','Work'],capture_output=True,text=True).stdout.split('\n') if p]
JI=re.compile(r'別集|别集|總集|总集|文史|詩文評|楚辭|詩集|文集|集部|章奏')
SHI=re.compile(r'釋|释|道家|道書|道教|神仙|外丹|佛|大乘|小乘|譯經|賢聖|有譯|宗教|道藏')
BUD={'開元釋教錄','貞元新定釋教目錄','古今譯經圖紀','續古今譯經圖紀','大唐內典錄','大周刊定眾經目錄','眾經目錄','歷代三寶紀'}
def cls(d):
    ie=d.get('indexed_by') or []
    for e in ie:
        if e.get('source')=='中國古籍總目':
            s=e.get('section') or ''
            if s.startswith('集部'): return '集'
            if s.startswith('子部/釋家類') or s.startswith('子部/道家類'): return '释道'
            return '他:'+s.split('/')[0]
    if any(e.get('source') in BUD for e in ie): return '释道'
    secs=[e.get('section') or '' for e in ie]
    if any(JI.search(s) for s in secs): return '集?'
    if any(SHI.search(s) for s in secs): return '释道?'
    return 'nosec' if not any(secs) else '他'
rows=collections.defaultdict(list); tot=collections.Counter()
for p in ids:
    d=json.load(open(p))
    if d.get('subtype') in ('article','poem','fu','chapter'): continue
    c=cls(d); tot[c]+=1
    if c not in ('集','释道','集?','释道?'): continue
    desc=((d.get('description') or {}).get('text') or '').strip()
    n=len({e.get('source') for e in d.get('indexed_by') or []})
    if not desc: q='甲' if n>=4 else ('乙' if n>=2 else '丙')
    elif len(desc)<30: q='占位'
    elif len(desc)<60: q='过简'
    else: q='足'
    rows[q].append((d['id'],d['title'],c,n,len(desc),';'.join(sorted({e.get('source') for e in d.get('indexed_by') or []}))))
print('分类计数',dict(tot))
for q,l in rows.items():
    print(q,len(l),dict(collections.Counter(r[2] for r in l)))
    if q!='足':
        with open(f'{out}/队列-{q}.tsv','w') as f:
            f.write('id\t题名\t线分类\t著录源数\tdescription字数\t著录源\n')
            for r in sorted(l,key=lambda r:(r[2],r[1])): f.write('\t'.join(map(str,r))+'\n')
