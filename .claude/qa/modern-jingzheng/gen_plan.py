#!/usr/bin/env python3
"""民国精整批 1：按版本年上限（edition_bound）找出 period=modern 而版本明属清代的 Work，产出断代勘误计划与待核表。
用法（在 book-index 根目录）：python3 .claude/qa/modern-jingzheng/gen_plan.py
依赖：ripgrep（找 Book）、标准库。只读，写 .claude/qa/modern-jingzheng/ 下的 TSV。
"""
import json, re, os, subprocess, collections, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
os.chdir(ROOT)
REIGN = '順治|康熙|雍正|乾隆|嘉慶|道光|咸豐|同治|光緒|宣統'
QREIGN = re.compile(r'^(清)?(%s)' % REIGN)                       # 清＋年号：确证清代
QGENERIC = re.compile(r'^清(末|刻|抄|鈔|稿|印|寫|間|初|中|季|代|活字|鉛印|石印)')  # 泛称「清刻本」「清末稿本」
MTOK = re.compile(r'民國|民国|^(19[1-9]\d)')
SPAN = re.compile(r'清.*(至|民國)|(民國).*清|重修|增刻|重印|修補|修民國')      # 跨代合成项：不作确证
HOLD_COLL = {  # 作者文集、丛编之类，陆续成编，首刻在清不足以定整部成书之代 → 待核
    'd59f2ogb4bnm', 'd59fsdi87wn7', 'd59fyn7tsi6a', 'd59fsedhtngl', 'd59fsgj2lvk1', 'd59fyrkiapz4', 'd59fyvquar5s'}

def rg_modern():
    out = subprocess.run(['rg', '-l', '"period": "modern"', 'Work', '--glob', '*.json'], capture_output=True, text=True).stdout.split('\n')
    W = {}
    for f in out:
        if not f: continue
        d = json.load(open(f, encoding='utf-8'))
        if d.get('subtype') == 'article': continue
        W[d['id']] = (f, d)
    return W

def books_of(W):
    pat = os.path.join(HERE, '.ids.tmp')
    open(pat, 'w').write('\n'.join('"work_id": "%s"' % k for k in W))
    fs = subprocess.run(['rg', '-l', '-F', '-f', pat, 'Book', '--glob', '*.json'], capture_output=True, text=True).stdout.split('\n')
    os.remove(pat)
    BF = collections.defaultdict(list)
    for f in fs:
        if f:
            b = json.load(open(f, encoding='utf-8')); BF[b['work_id']].append(b)
    return BF

def strip(s): return re.sub(r'[（(][^）)]*[）)]', '', s)

def editions(d, BF):
    out = []
    for s in d.get('indexed_by', []):
        sm = s.get('summary', '')
        if '個版本' in sm and '：' in sm:
            out += [('總目', t.strip()) for t in re.split(r'[；;]', strip(sm.split('：', 1)[1])) if t.strip()]
    for b in BF.get(d['id'], []):
        if b.get('edition'): out.append(('Book', b['edition']))
        dt = b.get('dating') or {}
        if dt.get('era') == '清': out.append(('Book.dating', '清' + str(dt.get('reign') or '')))
    return out

def author_life(d, EP):
    a = (d.get('authors') or [{}])[0]
    e = a.get('entity_id')
    if e and e in EP:
        x = json.load(open(EP[e], encoding='utf-8')).get('dates') or {}
        return a.get('name'), x.get('birth'), x.get('death')
    return a.get('name'), None, None

def main():
    W = rg_modern(); BF = books_of(W)
    ids = {a['entity_id'] for _, d in W.values() for a in d.get('authors', []) if a.get('entity_id')}
    EP = {}
    for f in glob.glob('Entity/*/*/*/*.json'):
        b = os.path.basename(f).split('-')[0]
        if b in ids: EP[b] = f
    plan, hold_mixed, hold_span, hold_other = [], [], [], []
    straddle = []
    for k, (f, d) in sorted(W.items()):
        ed = editions(d, BF)
        toks = [t for _, t in ed]
        q = [t for t in toks if QREIGN.search(t) or QGENERIC.search(t)]
        m = [t for t in toks if MTOK.search(t)]
        name, b, de = author_life(d, EP)
        is_zhi = d['title'].endswith('志') or any('方志類' in (s.get('section') or '') or s.get('source') == '中國地方志總目提要' for s in d.get('indexed_by', []))
        if q:
            qc = [t for t in q if not SPAN.search(t)]       # 确证项
            if not qc:
                hold_span.append((k, d['title'], name, b, de, '；'.join(sorted(set(q)))[:60], '清代与民国合成之版本项，未能确证初稿之代'))
            elif not m:
                plan.append((k, d['title'], name, b, de, qc[0], 'pure'))
            elif k in HOLD_COLL:
                hold_mixed.append((k, d['title'], name, b, de, qc[0], '作者文集／丛编陆续成编，首刻在清而后有民国增补，整部成书之代待核'))
            elif is_zhi:
                hold_mixed.append((k, d['title'], name, b, de, qc[0], '方志类：清刻与民国刊同题，可能同题异书误并（先查并条）'))
            elif not QREIGN.search(qc[0]):
                hold_mixed.append((k, d['title'], name, b, de, qc[0], '仅泛称「清某本」而另有民国本，不据以改'))
            else:
                plan.append((k, d['title'], name, b, de, qc[0], 'mixed'))
        else:
            # 无清代版本证据：撰人跨 1912 者，period=modern 只由撰人朝代传播而来，列待核
            if (not d.get('title', '').startswith('[民國')) and b and b < 1890 and (de is None or de >= 1912):
                straddle.append((k, d['title'], name, b, de, '；'.join(sorted(set(m)))[:50] or '（无版本年）', ''))
    def w(fn, rows, head):
        with open(os.path.join(HERE, fn), 'w', encoding='utf-8') as o:
            o.write('\t'.join(head) + '\n')
            for r in rows: o.write('\t'.join('' if x is None else str(x) for x in r) + '\n')
    H = ['id', '题名', '首位撰人', '生', '卒', '证据版本', '备注']
    w('断代勘误计划-改清.tsv', plan, H)
    w('待核-清刻与民国本并存.tsv', hold_mixed + hold_span, H)
    w('待核-撰人跨1912而仅民国本.tsv', straddle, ['id', '题名', '首位撰人', '生', '卒', '版本', '备注'])
    print('plan', len(plan), collections.Counter(r[-1] for r in plan), 'hold', len(hold_mixed) + len(hold_span), 'straddle', len(straddle))
main()
