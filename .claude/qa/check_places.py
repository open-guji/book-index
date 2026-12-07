#!/usr/bin/env python3
"""people.places[] 检查（2026-12-06，A12；草案 ai-team domain/专名/规划/地名关联-schema草案-2026-12-06.md）。
用法：python3 .claude/qa/check_places.py [仓根]
ERROR：L01 只许 people，places 为非空数组，项为对象，role／place_id／sources 必填，sources 项是带 title 的引文对象；
       L02 place_id 须指 place 条且未并／未退役；
       L03 无未知键；role 在 生／卒／葬／居／寓／祖籍 内；year 为非 0 整数；text 非空串。
WARN： L04 同人同 role 同 place_id 重复；L05 place 朝代条的朝代与人物朝代不相容。
印出「扫 N 檔、含 places M 檔、项 K」，防扫 0 文件假绿。有 ERROR 退出码 1。"""
import json, os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
ROLE = {'生', '卒', '葬', '居', '寓', '祖籍'}
KEYS = {'role', 'place_id', 'text', 'year', 'date_text', 'basis', 'sources'}
recs = {}; scanned = 0
for r, _, fs in os.walk(os.path.join(ROOT, 'Entity')):
    for f in fs:
        if not f.endswith('.json'): continue
        scanned += 1
        try: d = json.load(open(os.path.join(r, f), encoding='utf-8'))
        except Exception: continue
        recs[d.get('id')] = d
dyn_name = {i: d.get('primary_name') for i, d in recs.items() if d.get('subtype') == 'dynasty'}
def live(i): o = recs.get(i); return o if o and not o.get('merged_into') and not o.get('retired') else None
def _n(x): return x[1:] if len(x) == 2 and x[0] in '北南東西趙' else x
def compat(pd, ods):
    if not pd or not ods: return True
    p = _n(pd)
    return any(_n(a) == p or a in pd or pd in a for a in ods)
E = []; W = []; nfile = nitem = 0
for i, d in recs.items():
    pl = d.get('places')
    if pl is None: continue
    nfile += 1
    if d.get('subtype') != 'people': E.append((i, 'L01 非 people 不得有 places')); continue
    if not isinstance(pl, list) or not pl: E.append((i, 'L01 places 须为非空数组')); continue
    seen = set()
    for x in pl:
        nitem += 1
        if not isinstance(x, dict): E.append((i, 'L01 项须为对象')); continue
        bad = set(x) - KEYS
        if bad: E.append((i, 'L03 未知键 %s' % sorted(bad)))
        for k in ('role', 'place_id'):
            if not x.get(k): E.append((i, 'L01 %s 必填' % k))
        ss = x.get('sources')
        if not ss: E.append((i, 'L01 sources 必填'))
        for s in ss or []:
            if not (isinstance(s, dict) and s.get('title')): E.append((i, 'L01 sources 项须为带 title 的引文对象'))
        if x.get('role') and x['role'] not in ROLE: E.append((i, 'L03 role 不在枚举：%r' % x['role']))
        if 'text' in x and not (isinstance(x['text'], str) and x['text']): E.append((i, 'L03 text 须为非空字符串'))
        y = x.get('year')
        if y is not None and (not isinstance(y, int) or isinstance(y, bool) or y == 0): E.append((i, 'L03 year 须为非 0 整数'))
        p = None
        if x.get('place_id'):
            p = live(x['place_id'])
            if not p or p.get('subtype') != 'place': E.append((i, 'L02 place_id 不存在／已并／非 place：%s' % x['place_id']))
        key = (x.get('role'), x.get('place_id'))
        if key in seen: W.append((i, 'L04 同 role 同地重复：%s' % (key,)))
        seen.add(key)
        if p and d.get('dynasty') and p.get('dynasty_ids'):
            ods = {dyn_name.get(z) for z in p['dynasty_ids'] if dyn_name.get(z)}
            if not compat(d['dynasty'], ods): W.append((i, 'L05 地名朝代 %s 与人物朝代 %s 不相容' % (sorted(ods), d['dynasty'])))
print('扫 %d 檔、含 places %d 檔、项 %d；ERROR %d，WARN %d' % (scanned, nfile, nitem, len(E), len(W)))
for e in E[:30]: print('  ERROR', e)
for w in W[:30]: print('  WARN', w)
sys.exit(1 if E else 0)
