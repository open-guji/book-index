import json,re,glob,collections,sys
import os,subprocess
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
PAT=[r'見著錄於',r'其著錄之文',r'本書之目賴之',r'^[^，。]{0,24}(撰|編|輯|著|纂|注|述|集)$',r'^[^，。]{0,20}(舊題撰|舊題編|舊題輯)$',r'^[一二三四五六七八九十百千兩\d]+(卷|篇|冊)$',r'別集之屬',r'經注之屬',r'諸志按語',r'諸家按語',r'按語言其',r'之注釋',r'其文附原典以行',r'所收為其人之詩文',r'^諸志不著撰人$',r'^《[^》]+》收錄$',r'^本書為',r'^其[^，。]{0,10}佚文',r'^本書惟.*一志著錄',r'諸志所著之數有異',r'列於[^，。]*$',r'^[一二三四五六七八九十百\d]+卷$']
def resid(t):
    out=[]
    for s in t.split('。'):
        s=s.strip()
        if not s: continue
        if any(re.search(p,s) for p in PAT): continue
        out.append(s)
    return out

# 用法：python3 retract_template.py dry|apply  —— 撤回机读样板体 description（纯拼装「某某撰。N卷。見著錄於《志》。其著錄之文…」及「《某志》收錄。」，无实质事实）
# 范围：period 为 five-dynasties／liao-jin-yuan 的书籍层（subtype 空）。有实质事实的（resid 非空）保留。
def works():
    for per in ('five-dynasties','liao-jin-yuan'):
        fs=subprocess.run(['rg','-l0',f'"period": "{per}"','Work','--glob','*.json'],capture_output=True,text=True).stdout.split('\0')[:-1]
        for f in fs: yield f
if __name__=='__main__':
    apply=sys.argv[1]=='apply'; rows=[]
    for f in works():
        d,fmt=jio.load(f)
        if d.get('subtype') is not None or d.get('period') not in ('five-dynasties','liao-jin-yuan'): continue
        t=(d.get('description') or {}).get('text','') or ''
        if not t or ('見著錄於' not in t and not t.endswith('收錄。')): continue
        if resid(t): continue
        rows.append((d['id'],d['title'],t))
        if apply:
            del d['description']
            jio.addnote(d,'2026-12-04 五代遼金元精整：撤回機讀樣板體 description（僅由撰人、卷數、著錄志書拼成，無實質事實，原文見 .claude/qa/wudai-liaojinyuan-jingzheng/撤回清单.tsv）。')
            rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']='2026-12-04'
            jio.save(f,d,fmt)
    if apply:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'撤回清单.tsv'),'w',encoding='utf-8') as o:
            o.write('id\t题名\t撤回前description\n')
            for i,ti,t in sorted(rows): o.write(f"{i}\t{ti}\t{t.replace(chr(9),' ').replace(chr(10),' ')}\n")
    print(len(rows))
