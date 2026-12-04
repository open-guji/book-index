import subprocess,sys
sys.path.insert(0,'.')
from a3_pairs import P
apply='--apply' in sys.argv
for k,d,w in P:
    cmd=['python3','/home/user/book-index/.claude/qa/mergework.py','--keeper',k,'--drop',d,'--rule','同書異部重複立條（題名卷數同＋撰人同 entity＋同一總目兩處著錄）','--why',w,'--by','清經史二輪']+(['--apply'] if apply else [])
    r=subprocess.run(cmd,capture_output=True,text=True,cwd='/home/user/book-index')
    print('####',k,'<-',d,'rc=',r.returncode); print(r.stdout[-1500:]); 
    if r.returncode: print(r.stderr[-500:])
