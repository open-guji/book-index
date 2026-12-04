#!/usr/bin/env python3
"""清·经史第二轮 C-3：分母内 Work 作者位中「机构名」（plan_new.py 因机构不建人物而搁置者）按 collective 新建。
口径：作者位无 entity_id、全库 Entity 主名别名（宽归一）无同名、作者位 dynasty 为清；名含机构词尾（局／所／館／院／學堂／公司／衙門／司／廳／署／會／社／處／部…），
不含缺字（□／?／⿰）、非堂號室名、非多机构并列、非「某氏」。产出 org-plan.json：[{name, dynasty, slots:[…]}]，交 apply_org.py。
    python3 plan_org.py <输出目录>"""
import collections, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
QA = os.path.abspath(os.path.join(HERE, '..'))
ROOT = os.path.abspath(os.path.join(QA, '..', '..'))
sys.path[:0] = [QA, os.path.join(QA, 'dedup-u5-author-gap')]
import plan_u5 as U  # noqa: E402
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
idx = collections.defaultdict(set)
for f in glob.glob(os.path.join(ROOT, 'Entity/*/*/*/*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for n in {d.get('primary_name')} | {x.get('name') for x in d.get('alt_names') or [] if isinstance(x, dict)}:
        if n: idx[U.loose(n)].add(d['id'])
ORG = re.compile(r'(局|所|館|院|學堂|学堂|學校|學社|公司|衙門|司|廳|署|會|公會|社|處|部|廠|號|銀號|行|房|科|團|學|堂)$')
BAD = re.compile(r'[□囗?？⿰⿱⿲⿳]|[（(]|氏|主人|野史|山館|山房|草堂|世恩堂|壽思堂|繹堂|制$|兵部戶部|^劉友院$|^謝太院$|^王綸部$')
held = collections.Counter(); groups = collections.defaultdict(list)
for p in glob.glob(os.path.join(ROOT, 'Work/*/*/*/*.json')):
    raw = open(p, encoding='utf-8').read()
    if '"period": "qing"' not in raw: continue
    d = json.loads(raw)
    if d.get('merged_into') or d.get('subtype') == 'article' or d.get('period') != 'qing': continue
    if not any((ib.get('section') or '').startswith(('經部', '史部')) for ib in d.get('indexed_by') or []): continue
    for slot, a in enumerate(d.get('authors') or []):
        if not isinstance(a, dict) or a.get('entity_id') or not a.get('name'): continue
        n = a['name']; dy = a.get('dynasty') or ''
        if idx.get(U.loose(n)): continue
        if dy != '清': continue
        if not (4 <= len(n) <= 14) and not re.fullmatch('[㐀-鿿]{3}', n): held['長度'] += 1; continue
        if BAD.search(n): held['缺字或非机构'] += 1; continue
        if not ORG.search(n): held['无机构词尾'] += 1; continue
        groups[n].append({'path': os.path.relpath(p, ROOT), 'id': d['id'], 'title': d.get('title') or '', 'slot': slot, 'name': n, 'dynasty': dy, 'role': a.get('role')})
plan = [{'name': n, 'dynasty': '清', 'slots': ss} for n, ss in sorted(groups.items())]
json.dump(plan, open(os.path.join(out, 'org-plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
with open(os.path.join(out, 'org-plan.tsv'), 'w', encoding='utf-8') as f:
    f.write('机构名\t作者位数\t书名（至多3）\n')
    for g in plan: f.write('%s\t%d\t%s\n' % (g['name'], len(g['slots']), '；'.join(dict.fromkeys(s['title'] for s in g['slots']))[:80]))
print('新建机构', len(plan), '作者位', sum(len(g['slots']) for g in plan), '不建', dict(held))
