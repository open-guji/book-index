#!/usr/bin/env python3
"""宋二轮·作者 C1：以已存档的 CBDB 原始数据（项目文件 jingzheng/song-r2/cbdb-raw-*.jsonl.gz）补宋作者 Entity 的空槽：
生卒（或指数年）、籍贯文本、字号别名、wikidata_id。只补空槽、不改既有值；校验失败的不补并入 skip 表。
输出 plan_c1.json、证据-c1.tsv（逐字段前后）、skip-c1.tsv。依赖 /tmp 下 ents.pkl／allpeople.pkl／cbinfo.pkl（见 README）。"""
import pickle, json, csv, unicodedata, collections, re, os
from opencc import OpenCC
cc = OpenCC('s2t')
VM = str.maketrans({'吕': '呂', '呉': '吳', '彦': '彥', '徳': '德', '説': '說', '髙': '高', '脩': '修', '絶': '絕', '爕': '燮', '兎': '兔', '悳': '德', '惪': '德', '淸': '清', '㠯': '以'})
def nm(s): return cc.convert(unicodedata.normalize('NFKC', s or '')).translate(VM)
S = '/tmp/claude-0/s/'
ents = pickle.load(open(S + 'ents.pkl', 'rb'))
info = pickle.load(open(S + 'cbinfo.pkl', 'rb'))
allp = pickle.load(open(S + 'allpeople.pkl', 'rb'))
prim = collections.defaultdict(set)
for i, e in allp.items(): prim[nm(e['primary_name'])].add(i)
TYPEMAP = {'字': '字', '室名、別號': '號', '諡號': '諡號', '别名、曾用名': '別名', '行第': '行第', '小字': '小字', '小名': '小字', '賜號': '賜號',
           '封爵': '封爵', '俗姓': '俗姓', '本姓': '俗姓', '廟號': '廟號', '法號': '法號', '俗名': '本名', '尊號': '別稱'}
def per(y):
    return 'sui-tang' if y < 907 else 'five-dynasties' if y < 960 else 'song' if y < 1279 else 'liao-jin-yuan' if y < 1368 else 'ming' if y < 1644 else 'qing' if y < 1912 else 'modern'
plan = []; skip = []; ev = []
for eid, i in sorted(info.items()):
    path, d = ents[eid]
    if d.get('subtype') != 'people' or d.get('merged_into'): continue
    ex = d.get('external_ids') or {}
    if int(ex.get('cbdb_id') if not isinstance(ex.get('cbdb_id'), list) else ex['cbdb_id'][0]) != i['cb']: skip.append((eid, d['primary_name'], 'cbdb_id 异'))
    if not (i['name_ok'] and i['per_ok']): skip.append((eid, d['primary_name'], 'CBDB 校验未过(name_ok=%s per_ok=%s)' % (i['name_ok'], i['per_ok']))); continue
    sup = set(d.get('suppressed_fields') or [])
    ch = {}
    dt = d.get('dates') or {}
    has_d = bool(dt.get('birth') or dt.get('death') or dt.get('floruit'))
    by, dy, iy = i['by'], i['dy'], i['iy']
    ep = d.get('period')
    if not has_d and 'dates' not in sup:
        ok = True; why = ''
        if by and dy and (dy < by or dy - by > 110): ok = False; why = '生卒不合常理 %s-%s' % (by, dy)
        yrs = [y for y in (by, dy, iy) if y]
        if yrs and ep and ep not in ('song', 'liao-jin-yuan') and False: pass
        if ok and (by or dy):
            nd = {}
            if by: nd['birth'] = by
            if dy: nd['death'] = dy
            nd['basis'] = 'cbdb'
            ch['dates'] = nd
        elif ok and iy:
            ch['dates'] = {'floruit': [iy, iy], 'basis': 'cbdb:index_year'}
        elif not ok: skip.append((eid, d['primary_name'], why))
    elif has_d and not dt.get('death') and dy and (dt.get('birth') in (None, by) or not by) and not dt.get('floruit') and 'dates' not in sup:
        # 仅有生年而无卒年，CBDB 生年一致者补卒年
        if dt.get('birth') and by and dt['birth'] == by and dy > by and dy - by <= 110:
            nd = dict(dt); nd['death'] = dy; ch['dates'] = nd
    if not d.get('native_place') and i['addr'] and 'native_place' not in sup:
        ch['native_place'] = i['addr']; ch['native_place_basis'] = 'CBDB %d index_addr（2026-12-04 宋精整二輪·作者 CBDB enrich）' % i['cb']
    if not ex.get('wikidata_id') and re.fullmatch(r'Q\d+', i['wd'] or '') and 'wikidata_id' not in sup:
        ch['wikidata_id'] = i['wd']
    have = {nm(d['primary_name'])} | {nm(a['name']) for a in d.get('alt_names') or []}
    adds = []
    for t, n in i['aliases']:
        if t not in TYPEMAP or not n or len(n) < 2: continue
        k = nm(n)
        if k in have: continue
        if cc.convert(n) != n and k in have | {nm(n)}: pass
        if re.search(r'[A-Za-z0-9]', n) or (OpenCC('t2s').convert(n) == n and cc.convert(n) != n): continue   # 简体写法或含拉丁字母，不补
        if k in nm(d['primary_name']): continue   # 只是本名的一截
        if prim.get(k) and prim[k] - {eid}: skip.append((eid, d['primary_name'], '别名「%s」与他人 primary_name 同名，不补' % n)); have.add(k); continue
        have.add(k); adds.append({'name': n, 'type': TYPEMAP[t]})
    if adds and 'alt_names' not in sup: ch['alt_names_add'] = adds
    if ch: plan.append({'eid': eid, 'name': d['primary_name'], 'cbdb': i['cb'], 'path': os.path.relpath(path, '/home/user/book-index') if path.startswith('/') else path, 'ch': ch})
json.dump(plan, open('plan_c1.json', 'w'), ensure_ascii=False, indent=1)
with open('证据-c1.tsv', 'w') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['entity_id', '姓名', 'cbdb_id', '字段', '新值', '依据'])
    for p in plan:
        for k, v in p['ch'].items():
            if k == 'native_place_basis': continue
            w.writerow([p['eid'], p['name'], p['cbdb'], k, json.dumps(v, ensure_ascii=False), 'CBDB %d（api 2026-12-04 抓取，原始数据存项目文件）' % p['cbdb']])
with open('skip-c1.tsv', 'w') as f:
    csv.writer(f, delimiter='\t').writerows(skip)
c = collections.Counter(k for p in plan for k in p['ch'])
print(len(plan), c, 'skip', len(skip))
