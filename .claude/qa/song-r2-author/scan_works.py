import json,sys,os,collections
files=[l.strip() for l in open('/tmp/claude-0/s/songworks.txt')]
# entity index: load lazily by id -> path
import subprocess
ents={}
works=[]
for f in files:
    try: w=json.load(open(f))
    except Exception as e: continue
    if w.get('subtype')=='article' or w.get('merged_into'): continue
    works.append((f,w))
print(len(works))
eids=set()
for f,w in works:
    for a in w.get('authors') or []:
        if a.get('entity_id'): eids.add(a['entity_id'])
print('entities',len(eids))
json.dump(sorted(eids),open('/tmp/claude-0/s/eids.json','w'))
c=collections.Counter()
for f,w in works:
    au=w.get('authors') or []
    c['noauthors' if not au else 'hasauthors']+=1
    if au and not any(a.get('entity_id') for a in au): c['authors_no_entity']+=1
print(c)
import pickle; pickle.dump([(f,w) for f,w in works],open('/tmp/claude-0/s/works.pkl','wb'))
