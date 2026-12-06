import pickle,json,os,sys,subprocess
n=int(sys.argv[1]); size=950
mchanged,nw=pickle.load(open('/home/user/lane/plan.pkl','rb'))
nw=sorted(nw,key=lambda x:x[1]['id'])
items=(mchanged if n==1 else [])+nw[(n-1)*size-(0 if n==1 else len(mchanged)*0):][:0]
if n==1: sel=mchanged+nw[:size]
else: sel=nw[size*(n-1):size*n]
for p,d in sel:
    os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print(len(sel))
