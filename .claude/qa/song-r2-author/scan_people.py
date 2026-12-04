import os,json,pickle,time
t=time.time()
idx={}
n=0
for root,dirs,files in os.walk('Entity'):
    for fn in files:
        if not fn.endswith('.json'): continue
        try: d=json.load(open(os.path.join(root,fn)))
        except: continue
        if d.get('subtype')!='people' or d.get('merged_into'): continue
        n+=1
        idx[d['id']]={k:d.get(k) for k in ('id','primary_name','alt_names','dynasty','period','dates','external_ids','native_place')}
        idx[d['id']]['path']=os.path.join(root,fn)
print(n,time.time()-t)
pickle.dump(idx,open('/tmp/claude-0/s/allpeople.pkl','wb'))
