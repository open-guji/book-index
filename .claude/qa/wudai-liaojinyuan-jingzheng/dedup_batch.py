# 用法：python3 dedup_batch.py dry|apply 组文件.tsv   组文件：keeper<TAB>drops(逗号)<TAB>rule<TAB>why
# 一次扫描（backrefs.scan 缓存）连跑多组 mergework。
import sys,os,io,contextlib
HERE=os.path.dirname(os.path.abspath(__file__)); QA=os.path.join(HERE,'..'); sys.path.insert(0,QA)
import backrefs, mergework
_orig=backrefs.scan; _cache={}
def scan(root=None):
    if 'v' not in _cache: _cache['v']=_orig(root)
    return _cache['v']
backrefs.scan=scan
mode=sys.argv[1]
for line in open(sys.argv[2],encoding='utf-8'):
    if not line.strip() or line.startswith('#'): continue
    k,ds,rule,why=line.rstrip('\n').split('\t')[:4]
    print('#####',k,ds,flush=True)
    args=['--keeper',k,'--drop',ds,'--rule',rule,'--why',why]
    if mode=='apply': args.append('--apply')
    try: mergework.main(args)
    except SystemExit as e: print('EXIT',e)
    except Exception as e: print('ERR',repr(e))
