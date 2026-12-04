#!/usr/bin/env python3
"""宋二轮·作者 批1 计划：无撰人 Work 据《經義考》（注「宋志N卷」与本条卷数相合）或《直齋書錄解題》明载撰人补作者位。
乾跑出 plan_b1.json 与 证据-b1.tsv；落库见 apply_b1.py。需 /tmp 下由全库扫出的 works.pkl／allpeople.pkl（见 README 的 scan 说明）。"""
import csv, pickle, re, collections, unicodedata, json, sys, os
from opencc import OpenCC
cc = OpenCC('s2t')
VM = str.maketrans({'吕': '呂', '呉': '吳', '彦': '彥', '徳': '德', '説': '說', '髙': '高', '脩': '修', '絶': '絕', '爕': '燮', '兎': '兔'})
def nm(s): return cc.convert(unicodedata.normalize('NFKC', s)).translate(VM)
S = '/tmp/claude-0/s/'
idx = pickle.load(open(S + 'allpeople.pkl', 'rb'))
works = {w['id']: w for f, w in pickle.load(open(S + 'works.pkl', 'rb'))}
SONGF = {'北宋', '南宋', '宋', '趙宋', '宋末元初', '五代', '南唐', '吳越', '後蜀', '後周', '遼', '金'}
by = collections.defaultdict(list)
for i, e in idx.items(): by[nm(e['primary_name'])].append(e)
ew = collections.defaultdict(list)
for i, w in works.items():
    for a in w.get('authors') or []:
        if a.get('entity_id'): ew[a['entity_id']].append(w.get('period'))
# 人工覆盖：名字 -> entity_id（异写／同名取舍），None 表示强制新建
OVERRIDE = {
    ('d59f2q3xg4qp', '黃幹'): 'hixhd2h9bii4',   # 孝經本旨：黃幹＝黃榦（勉齋）
    ('d59f2ptrm03l', '周燔'): 'hixhd2h9bplz',   # 无朝代同名唯一，名下《九江易傳》亦无朝代
    ('d59f2q87ncox', '沈滋仁'): 'hixicaba47a2',  # 同名唯一，名下《春秋正名頤隱要旨》同属春秋学
    ('d59f2q7xz01s', '李舜臣'): 'hixi702mtg5c',   # 四同名取南宋一人（宋史：字子思，隆州井研人，乾道二年進士）
    ('d59f2q0eej9d', '劉炳'): 'hixicdy3hjx9',     # 六同名取南宋一人（閩書：字韜仲，建陽人，兄爚）
    ('d59f2pvpudxe', '陳師道'): None,             # 經義考引吳曾：此陳師道為建安人、殿中侍御史，非後山陳師道，故另立
    ('d59f2pz9tp1d', '劉本'): None, ('d59f2q385wxt', '劉宇'): None, ('d59f2q220vep', '李棠'): None, ('d59f2pt9708y', '李浹'): None,
}
SKIP = {'d59f2pujpcsh'}   # 毛詩圖：与《補梁書藝文志》注出《七錄》者是否一書未核，不补
rows = list(csv.reader(open(S + 'jyk.tsv'), delimiter='\t'))
plan = []; ev = []
def pick(wid, name):
    k = (wid, name)
    if k in OVERRIDE: return OVERRIDE[k], 'override'
    es = by.get(nm(name), [])
    ok = [e for e in es if e.get('dynasty') in SONGF]
    if len(ok) == 1: return ok[0]['id'], 'unique'
    return None, 'none' if not es else ('noncompat' if not ok else 'multi')
for r in rows:
    wid, title, name, ref, n = r[:5]
    if wid in SKIP: continue
    w = works[wid]
    jy = [s for s in w['indexed_by'] if s['source'] == '經義考'][0]
    eid, how = pick(wid, name)
    if how == 'multi': print('MULTI', wid, title, name); continue
    plan.append(dict(wid=wid, title=title, orig=name, name=nm(name), eid=eid, how=how, basis='經義考', ref=ref, n=n,
                     jy=str(jy.get('summary') or '')[:120].replace('\n', ''), ti=str(jy.get('title_info'))))
# 直齋明载
ZC = {  # wid: (名, entity_id|None, 直齋原句)
    'd59f2q22nc3m': ('龔頤正', 'hixhd2h9bnlg', '秘書丞龔頤正養正撰'),
    'd59f2q1ajzlt': ('皮文璨', None, '鴻臚少卿襄陽皮文璨撰'),
    'd59f2pvmesch': ('宋咸', 'hixhd2h9bo0r', '祕書丞宋咸貫之撰'),
    'd59f2qaqhfcw': ('韓元吉', 'hixhd2h9bee8', '吏部尚書潁川韓元吉無咎撰'),
    'd59f2q0cud4y': ('晏殊', 'hixhd2h9bdjq', '丞相臨淄元獻公臨川晏殊同叔撰'),
    'd59f2psb64ua': ('種放', None, '工部侍郎終南種放明逸撰'),
    'd59f2pxu0av4': ('李覯', 'hixhd2h9bfbp', '太學說書南城李覯泰伯撰'),
}
have = {p['wid'] for p in plan}
for wid, (name, eid, q) in ZC.items():
    if wid in have:   # 常語：经义考一卷、直齋三卷，改以直齋为据
        plan = [p for p in plan if p['wid'] != wid]
    w = works[wid]
    plan.append(dict(wid=wid, title=w['title'], orig=name, name=name, eid=eid, how='zc', basis='直齋書錄解題', ref='', n='', jy=q, ti=''))
# 无实体者：同名 namesakes
for p in plan:
    p['namesakes'] = [e['id'] for e in by.get(nm(p['name']), []) if e['id'] != p['eid']] if not p['eid'] else []
    p['new'] = p['eid'] is None
json.dump(plan, open('plan_b1.json', 'w'), ensure_ascii=False, indent=1)
with open('证据-b1.tsv', 'w') as f:
    wr = csv.writer(f, delimiter='\t')
    wr.writerow(['work_id', '题名', '依据源', '依据原文', '著录撰人', '规范名', '挂接', 'entity_id', '同名他人'])
    for p in plan:
        e = idx.get(p['eid']) if p['eid'] else None
        wr.writerow([p['wid'], p['title'], p['basis'], (p['ti'] + ' ' + p['jy']).strip() if p['basis'] == '經義考' else p['jy'], p['orig'], p['name'],
                     '新建' if p['new'] else '挂既有(%s %s)' % (e['dynasty'], p['how']), p['eid'] or '', ','.join(p['namesakes'])])
print(len(plan), 'new', sum(p['new'] for p in plan))
