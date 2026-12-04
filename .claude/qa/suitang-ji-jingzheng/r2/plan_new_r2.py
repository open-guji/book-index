#!/usr/bin/env python3
"""隋唐集与释道二轮：库内无同名人物的印度论师、译经人新建实体（plan.json 交 dedup-u5-author-gap/apply_u5.py）。
变体名并为一人：眾賢＝衆賢＝尊者衆賢（說一切有部論師）、彌勒菩薩＝天竺彌勒、清辯＝分別明（般若燈論作者）、波羅頗迦羅密多羅＝迦羅密多羅。
    python3 plan_new_r2.py <输出目录>   （仓库根运行）"""
import glob, json, os, sys
GROUPS = [  # (主名, dynasty, [作者位名])
 ('僧遍智','唐',['僧遍智']),('世友','天竺',['世友']),('彌勒菩薩','天竺',['彌勒菩薩','天竺彌勒']),('護法','天竺',['護法']),
 ('眾賢','天竺',['眾賢','衆賢','尊者衆賢']),('清辯','天竺',['清辯','分別明']),('鬱楞迦聖者','天竺',['鬱楞迦聖者']),
 ('釋波羅頗迦羅密多羅','唐',['釋波羅頗迦羅密多羅','迦羅密多羅']),('法勝','天竺',['法勝']),('塞建地羅阿','天竺',['塞建地羅阿']),
 ('聖天','天竺',['聖天']),('大目乾連','天竺',['大目乾連']),('功德施','天竺',['功德施']),('法救','天竺',['法救']),('迦稱','天竺',['迦稱']),
 ('毘舍佉','天竺',['毘舍佉']),('摩咥利制吒','天竺',['摩咥利制吒']),('舍利子','天竺',['舍利子']),('李無諂','唐',['李無諂']),
 ('釋志淨','唐',['釋志淨']),('慧月','天竺',['慧月']),('提婆設摩','天竺',['提婆設摩']),
]
want = {l.split('\t')[0] for l in open('.claude/qa/suitang-ji-jingzheng/r2/撰人缺实体-基线.tsv', encoding='utf-8') if l.strip()}
byname = {}
for g in GROUPS:
    for n in g[2]: byname[n] = g
slots = {g[0]: [] for g in GROUPS}
for f in sorted(glob.glob('Work/*/*/*/*.json')):
    if os.path.basename(f).split('-')[0] not in want: continue
    d = json.load(open(f, encoding='utf-8'))
    if d.get('merged_into'): continue
    for i, au in enumerate(d.get('authors') or []):
        if isinstance(au, dict) and not au.get('entity_id') and au.get('name') in byname:
            slots[byname[au['name']][0]].append({'path': f, 'id': d['id'], 'title': d.get('title'), 'slot': i, 'name': au['name'], 'dynasty': au.get('dynasty'), 'role': au.get('role'), 'author_info': '', 'summary': ''})
plan = [{'name': m, 'dynasty': dy, 'cd': dy, 'cbdb': None, 'cbdb_cand': None, 'cbdb_n': 0, 'uris': [], 'namesakes': [], 'slots': slots[m]} for m, dy, _ in GROUPS if slots[m]]
os.makedirs(sys.argv[1], exist_ok=True)
json.dump(plan, open(os.path.join(sys.argv[1], 'plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('新建', len(plan), '人', sum(len(g['slots']) for g in plan), '位', [g['name'] for g in GROUPS if not slots[g[0]]])
