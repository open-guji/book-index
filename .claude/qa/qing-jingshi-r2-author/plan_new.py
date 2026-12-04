#!/usr/bin/env python3
"""清·经史第二轮 C-2 作者实体新建：分母内（period=qing、非 article、经史部）Work 的各作者位（不限首位）无 entity_id、全库（人物、机构等 Entity 的主名别名，宽归一）无同名、作者位有 dynasty 者，
按（名，dynasty）聚类新建人物（用户 11-02 定「查不到的也先建」，口径同 U5 第 3 批）。产出 plan.json，格式同 dedup-u5-author-gap/plan_u5.py，交 apply_u5.py 写库。
    python3 plan_books_new.py <输出目录>
不建：机构名、神号、缺字名、国别名、域外朝代（日本／朝鮮／江戶時代等另作专项）、作者位无 dynasty 者（太薄，留待有证据）、名非 2–6 个汉字、已撤回名单。
同名同代多部且含硃卷／谱牒／志类题名者拆单位建（同 U5）。"""
import collections, csv, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
QA = os.path.abspath(os.path.join(HERE, '..'))
ROOT = os.path.abspath(os.path.join(QA, '..', '..'))
sys.path[:0] = [QA, os.path.join(QA, 'dedup-u5-author-gap')]
import plan_u5 as U  # noqa: E402
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
NODYN = '--nodyn' in sys.argv   # 只处理作者位无 dynasty 者（用户 12-04 定：无朝代作者也建）
idx = collections.defaultdict(set)
for f in glob.glob(os.path.join(ROOT, 'Entity/*/*/*/*.json')):
    d = json.load(open(f, encoding='utf-8'))
    for n in {d.get('primary_name')} | {x.get('name') for x in d.get('alt_names') or [] if isinstance(x, dict)}:
        if n: idx[U.loose(n)].add(d['id'])
withdrawn = set()
for f in glob.glob(os.path.join(QA, 'dedup-part2-3', '*withdrawn.tsv')) + glob.glob(os.path.join(QA, 'dedup-part2-3', 'batch-*', '撤出*.tsv')):
    withdrawn |= {r.get('name') for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t') if r.get('name')}
FOREIGN_DY = U.FOREIGN | {'江戶時代', '明治時代', '大正時代', '昭和時代', '平安時代', '鎌倉時代', '室町時代', '奈良時代', '日本'}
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
      if U.ANON.search(n) or U.PLACEHOLDER.search(n): continue
      if idx.get(U.loose(n)): continue
      def hold(why): held[why] += 1
      if n in withdrawn: hold('已撤回'); continue
      if NODYN != (not dy): continue
      if dy and (dy in FOREIGN_DY or dy.endswith('時代')): hold('域外朝代'); continue
      if not re.fullmatch('[㐀-鿿\U00020000-\U0002ffff]{2,6}', n) or U.BROKEN.search(n): hold('名字不合'); continue
      if (len(n) >= 4 and U.ORG4.search(n)) or (len(n) == 3 and U.ORG3.search(n)): hold('机构'); continue
      if U.DEITY.search(n) or (len(n) <= 3 and n.endswith('公')) or (len(n) == 3 and n.endswith('氏')) or (len(n) == 2 and (n.endswith('氏') or n[0] == n[1])): hold('神号或氏'); continue
      if len(n) >= 4 and '·' not in n and U.GARBLE.fullmatch(n) and not n.startswith('釋'): hold('疑粘连'); continue
      if len(n) >= 3 and n[-1] in '藏並等': hold('疑粘连'); continue
      if U.COUNTRY.match(n) or U.DYPFX2.match(n) or (len(n) >= 4 and n[0] in U.DYPFX): hold('名前带国别朝代'); continue
      if re.search('失譯|失译', n): hold('失譯'); continue
      if re.search('[囗□]', n) or re.search(r'(堂|齋|斋|軒|閣|樓|館|室|廬|園|亭|庵|菴|山房|書屋|主人|居士|道人|散人|山人|老人|老叟|大師|叟|子|氏)$', n) or '氏' in n: hold('室名別號或尊稱'); continue
      t = d.get('title') or ''
      kind = 'exam' if re.search(r'硃卷|貢卷|試卷|闈墨|履歷', t) else 'pu' if re.search(r'譜|乘|家傳|族|世系', t) else 'zhi' if re.search(r'志|鄉土', t) else 'other'
      groups[(n, dy)].append({'path': os.path.relpath(p, ROOT), 'id': d['id'], 'title': t, 'slot': slot, 'name': n, 'dynasty': dy or None, 'role': a.get('role'), 'author_info': '', 'summary': '', '_k': kind})
plan = []
for (n, dy), ss in groups.items():
    split = len(ss) >= 2 and any(s['_k'] != 'other' for s in ss)
    for chunk in ([[s] for s in ss] if split else [ss]):
        for s in chunk: s.pop('_k', None)
        plan.append({'name': n, 'dynasty': dy or None, 'cd': U.coarse2(dy) if dy else None, 'cbdb': None, 'cbdb_cand': None, 'cbdb_n': 0, 'uris': [], 'namesakes': [], 'slots': chunk})
plan.sort(key=lambda g: (str(g['cd']), g['name']))
json.dump(plan, open(os.path.join(out, 'plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('新建人数', len(plan), '作者位', sum(len(g['slots']) for g in plan), '不建', dict(held))
