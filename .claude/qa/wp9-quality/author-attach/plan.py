#!/usr/bin/env python3
"""WP-9 作者实体补挂（单篇诗文）：给「所属总集＋同名唯一人物」的单篇作品首位作者位挂 entity_id（只读，出计划）。
    python3 plan.py <输出 tsv>

口径（2026-12-04）：
- 对象：Work 首位作者位无 entity_id、名字非占位名、有 related_works(collected_in) 且母 Work 题名在 ERA 表（总集断代表）者。
- 候选＝人物 Entity（非墓碑）的 primary_name 与该作者名逐字相同；alt_names 命中者不用（字号易撞）。
- 候选须 period 落在该总集的时代集合内；集内恰一人、且无「同名而 period 缺」者，才挂。多人（如王建唐／前蜀、李中二人）一概不挂，留待依卷次小传判。
- 只设 authors[0].entity_id，别的字段不动。
"""
import glob, json, os, sys, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
ANON = {'佚名', '無名氏', '失譯', '失名', '闕名', '不詳', '不详', '撰人不詳', '不著撰人', '釋氏', '缺名'}
ERA = {'列朝詩集': {'ming', 'liao-jin-yuan'}, '晚晴簃詩彙': {'qing', 'modern'}, '全唐詩': {'sui-tang', 'five-dynasties'}, '全唐文': {'sui-tang', 'five-dynasties'},
       '元詩紀事': {'liao-jin-yuan', 'song'}, '全晉文': {'jin', 'three-kingdoms'}, '全宋文': {'song', 'five-dynasties'}, '全後魏文': {'nanbeichao'},
       '全漢文': {'qin-han'}, '全後漢文': {'qin-han', 'three-kingdoms'}, '全三國文': {'three-kingdoms', 'qin-han', 'jin'}, '全梁文': {'nanbeichao'},
       '全隋文': {'sui-tang', 'nanbeichao'}, '全齊文': {'nanbeichao'}, '全北齊文': {'nanbeichao'}, '全後周文': {'nanbeichao'}, '全秦文': {'pre-qin', 'qin-han'},
       '全上古三代文': {'pre-qin'}}

def main():
    out = sys.argv[1]
    ents = collections.defaultdict(list)
    for p in glob.glob(os.path.join(ROOT, 'Entity/*/*/*/*.json')):
        d = json.load(open(p, encoding='utf-8'))
        if d.get('merged_into') or d.get('subtype') != 'people': continue
        ents[d.get('primary_name')].append((d['id'], d.get('period'), d.get('dynasty')))
    works = {}
    for p in glob.glob(os.path.join(ROOT, 'Work/*/*/*/*.json')):
        d = json.load(open(p, encoding='utf-8'))
        if d.get('merged_into'): continue
        a = d.get('authors') or []
        pars = [r.get('id') for r in d.get('related_works', []) if r.get('relation') == 'collected_in']
        works[d['id']] = (os.path.relpath(p, ROOT), d.get('title'), a[0] if a else None, pars)
    st = collections.Counter(); rows = []
    for wid, (p, t, a0, pars) in works.items():
        if not a0 or a0.get('entity_id') or not a0.get('name') or a0['name'] in ANON or not pars: continue
        pw = works.get(pars[0]); pt = pw[1] if pw else None
        era = ERA.get(pt)
        if era is None: st['无断代总集'] += 1; continue
        cands = ents.get(a0['name'], [])
        comp = [c for c in cands if c[1] in era]; unk = [c for c in cands if not c[1]]
        if not cands: st['无同名'] += 1
        elif unk: st['同名而period缺'] += 1
        elif len(comp) == 1: rows.append((wid, p, a0['name'], comp[0][0], pt)); st['可挂'] += 1
        elif not comp: st['同名而时代不合'] += 1
        else: st['同名多人'] += 1
    with open(out, 'w', encoding='utf-8') as f:
        f.write('id\tpath\tname\tentity_id\tanthology\n')
        for r in rows: f.write('\t'.join(r) + '\n')
    print(dict(st))
main()
