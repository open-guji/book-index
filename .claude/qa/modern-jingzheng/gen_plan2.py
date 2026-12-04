#!/usr/bin/env python3
"""民国精整批 2：把批 1 待核的「撰人跨 1912 而仅民国本」逐条核。新增证据源：所系 resources（国图／早稲田／東北大／全國漢籍／KORCIS 等馆藏标签）所载版本年与序年；
及《晚晴簃詩匯》单篇（该选本其余全标 qing，只此 119 篇因撰人 Entity 记「中華民國」而标 modern）。
用法（book-index 根目录）：python3 .claude/qa/modern-jingzheng/gen_plan2.py
产出：断代勘误计划-批2.tsv、待核-批2-证据不足.tsv。只读。
"""
import json, re, os, subprocess, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
os.chdir(ROOT); sys.path.insert(0, HERE)
import importlib.util
spec = importlib.util.spec_from_file_location('g1', os.path.join(HERE, 'gen_plan.py'))
src = open(os.path.join(HERE, 'gen_plan.py'), encoding='utf-8').read().replace('\nmain()\n', '\n')   # 复用批 1 的函数，不跑其 main
g1 = type(sys)('g1'); g1.__file__ = os.path.join(HERE, 'gen_plan.py'); exec(compile(src, 'gen_plan.py', 'exec'), g1.__dict__)

START = {'順治': 1644, '康熙': 1662, '雍正': 1723, '乾隆': 1736, '嘉慶': 1796, '道光': 1821, '咸豐': 1851, '同治': 1862, '光緒': 1875, '宣統': 1909}
FW = str.maketrans('０１２３４５６７８９', '0123456789')
CN = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}
def cn(s):
    s = s.translate(FW)
    if s == '元': return 1
    if s.isdigit(): return int(s)
    if '廿' in s: return 20 + CN.get(s.replace('廿', ''), 0)
    if '十' in s:
        a, b = s.split('十'); return (CN.get(a, 1) if a else 1) * 10 + CN.get(b, 0)
    return CN.get(s)
RY = re.compile(r'(%s)\s*(元|[0-9０-９]+|[一二三四五六七八九十廿]+)' % '|'.join(START))
GY = re.compile(r'[\[（(](1[6-9]\d\d)[\]）)]')
def years(text):
    """从一段版本标签取公元年：括注公历优先，其次年号纪年。"""
    if '民國' in text: return []   # 「民國 8(1882)」之类括注公历自相矛盾，不取
    ys = [int(x) for x in GY.findall(text)]
    if ys: return ys
    out = []
    for r, n in RY.findall(text):
        v = cn(n)
        if v: out.append(START[r] + v - 1)
    return out

def resource_texts(d):
    out = []
    for r in d.get('resources', []) or []:
        out.append(r.get('label') or '')
        md = r.get('metadata') or {}
        for k in ('edition', 'dating', 'date', 'year', 'publication'):
            if isinstance(md.get(k), str): out.append(md[k])
    return out

def main():
    W = g1.rg_modern(); BF = g1.books_of(W)
    ids = {a['entity_id'] for _, d in W.values() for a in d.get('authors', []) if a.get('entity_id')}
    import glob
    EP = {}
    for f in glob.glob('Entity/*/*/*/*.json'):
        b = os.path.basename(f).split('-')[0]
        if b in ids: EP[b] = f
    plan, hold = [], []
    for k, (f, d) in sorted(W.items()):
        name, b, de = g1.author_life(d, EP)
        zhi = d['title'].endswith('志') or any('方志類' in (s.get('section') or '') or s.get('source') == '中國地方志總目提要' for s in d.get('indexed_by', []))
        # 晚晴簃詩匯单篇：选本所收为清人之诗，全库其余 22,348 篇皆 qing
        if d.get('dynasty_basis') == '據《晚晴簃詩匯》所收':
            plan.append((k, d['title'], name, b, de, '晚晴簃詩匯', 'wanqing')); continue
        if d.get('subtype') == 'poem': hold.append((k, d['title'], name, b, de, '', '单篇诗，无晚晴簃詩匯依据')); continue
        texts = resource_texts(d)
        ys = sorted({y for t in texts for y in years(t)})
        qy = [y for y in ys if y <= 1911]; my = [y for y in ys if y >= 1913]
        if not qy:
            continue
        evid = '；'.join(t for t in texts if any(y <= 1911 for y in years(t)))[:70]
        if my and (zhi or d['id'] in g1.HOLD_COLL): hold.append((k, d['title'], name, b, de, evid, '馆藏标签清民并存，方志／文集待核')); continue
        if my: hold.append((k, d['title'], name, b, de, evid, '馆藏标签清民并存，不据以改')); continue
        if zhi: hold.append((k, d['title'], name, b, de, evid, '方志类，清刻与民国刊可能同题异书')); continue
        plan.append((k, d['title'], name, b, de, evid, 'resource'))
    H = ['id', '题名', '首位撰人', '生', '卒', '证据', '类']
    def w(fn, rows):
        with open(os.path.join(HERE, fn), 'w', encoding='utf-8') as o:
            o.write('\t'.join(H) + '\n')
            for r in rows: o.write('\t'.join('' if x is None else str(x) for x in r) + '\n')
    w('断代勘误计划-批2.tsv', plan); w('待核-批2-清民并存或证据不足.tsv', hold)
    done = {r[0] for r in plan} | {r[0] for r in hold}
    old = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, '待核-撰人跨1912而仅民国本.tsv'), encoding='utf-8')][1:]
    rest = [r for r in old if r[0] not in done]
    with open(os.path.join(HERE, '待核-撰人跨1912而仅民国本-批2后余.tsv'), 'w', encoding='utf-8') as o:
        o.write('\t'.join(['id', '题名', '首位撰人', '生', '卒', '版本', '备注']) + '\n')
        for r in rest: o.write('\t'.join(r) + '\n')
    print('批2 后余待核', len(rest))
    print('plan', len(plan), collections.Counter(r[-1] for r in plan), 'hold', len(hold))
main()
