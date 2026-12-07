# -*- coding: utf-8 -*-
"""三國精整三輪 Q3：description.text 內簡體字回正。僅改不見於本條 indexed_by 原文（±4 字窗）的字，原文即簡體者視為引文不動。
python3 r3_simp.py dry|apply IDS_FILE"""
import sys,os,glob,re
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
apply=sys.argv[1]=='apply'; T='2026-12-07'
M={'晋':'晉','别':'別','册':'冊','并':'並','吕':'呂','吴':'吳','删':'刪','经':'經','决':'決','叙':'敘','黄':'黃'}
ids=[l.split('\t')[0] for l in open(sys.argv[2]) if l.split('\t')[3]=='D09']
n=0;ch=0
for i in ids:
    rel=glob.glob(f'Work/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]; d,fmt=jio.load(rel)
    t=d['description']['text']
    src=' '.join(str(s.get(k) or '') for s in d.get('indexed_by',[])+d.get('emendated_by',[])+d.get('annotated_by',[]) for k in ('summary','title_info','author_info','section'))
    out=list(t); done=set()
    for m in re.finditer('['+''.join(M)+']',t):
        sn=t[max(0,m.start()-4):m.end()+4]
        if sn in src: continue
        out[m.start()]=M[m.group()]; done.add(m.group())
    nt=''.join(out)
    if nt==t: continue
    d['description']['text']=nt; n+=1; ch+=sum(1 for a,b in zip(t,nt) if a!=b)
    jio.addnote(d,f'{T} 三國精整三輪：description 內簡體字回正（{"、".join(sorted(done))}→{"、".join(M[c] for c in sorted(done))}），原文見於 indexed_by 者作引文不動。')
    rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']=T
    if apply: jio.save(rel,d,fmt)
print(n,'files',ch,'chars')
