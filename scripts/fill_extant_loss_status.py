#!/usr/bin/env python3
"""给未标 loss_status 却有传世证据的 Work 补标 extant（2026-12-17，GUJI 存佚补标）。

证据（任一）：indexed_by 含「中國古籍總目／欽定四庫全書總目／續修四庫全書／四庫全書存目叢書／
續修四庫全書總目提要／中國地方志總目提要／書目答問」（这些著录都以今存传本为对象）。
排除：任一 indexed_by 的 attested_status(_raw) 为佚/未見/闕/亡；著录文字含亡佚字样；已有 loss_status。
默认只报告；--apply 写入。清单写到 --out 目录。
"""
import json, glob, sys, os, re, collections, argparse
from multiprocessing import Pool

STRONG = ['中國古籍總目', '欽定四庫全書總目', '續修四庫全書', '四庫全書存目叢書',
          '續修四庫全書總目提要', '中國地方志總目提要', '書目答問']
CORE = {'中國古籍總目', '欽定四庫全書總目', '續修四庫全書', '四庫全書存目叢書', '中國地方志總目提要'}
NEG_ATT = {'佚', '未見', '闕', '亡', 'lost', 'not_seen', 'partial'}
NEG_TXT = re.compile(r'已佚|久佚|亡佚|佚失|散佚|無傳本|无传本|今佚|不傳|已亡|已失傳|今亡|失傳')
DATE = '2026-12-17'
NEG_DESC = re.compile(r'已佚|久佚|亡佚|今佚|佚失|散佚|不傳|已亡|今亡|無傳本|未見傳本|輯佚|輯本|鉤沉|鉤沈')
JI = re.compile(r'輯佚|輯本|輯存|玉函山房|漢學堂|黃氏逸書|漢魏遺書鈔|經典集林|問經堂|二酉堂|鉤沈|鉤沉|蒿廬|緯書集成|古微書|麓山精舍|七緯|緯書|緯本')

def only_jiben(ib):
    """总目著录的版本全是辑佚丛书本 → 原书已佚、赖辑本，应标部分流传而非传世。"""
    vs = []
    for i in ib:
        if i.get('source') == '中國古籍總目':
            vs += [v for v in re.sub(r'^共 \d+ 個版本：', '', i.get('summary', '')).split('；') if v]
    return bool(vs) and all(JI.search(v) for v in vs)


def classify(p):
    try:
        t = open(p, encoding='utf8').read(); d = json.loads(t)
    except Exception:
        return None
    if d.get('loss_status'):
        return (p, d.get('id'), 'marked', None)
    ib = d.get('indexed_by', [])
    srcs = [i.get('source', '') for i in ib]
    strong = [s for s in STRONG if s in srcs]
    if not set(strong) & CORE:
        return (p, d.get('id'), 'nostrong', None)
    if any((i.get('attested_status') in NEG_ATT) or (i.get('attested_status_raw') in NEG_ATT) for i in ib):
        return (p, d.get('id'), 'neg_att', strong)
    for i in ib:
        if i.get('source') not in ('中國古籍總目',) and NEG_TXT.search(' '.join(str(i.get(k, '')) for k in ('title_info', 'note'))):
            return (p, d.get('id'), 'neg_txt', strong)
    ds = d.get('description'); ds = ds.get('text', '') if isinstance(ds, dict) else str(ds or '')
    ts = ds + ' ' + ' '.join(str(i.get('summary', '')) + str(i.get('note', '')) for i in ib if i.get('source') != '中國古籍總目')
    if len(set(strong) & CORE) < 2 and NEG_DESC.search(ts):
        return (p, d.get('id'), 'neg_desc', strong)
    if strong == ['中國古籍總目'] and all('馆藏未载' in v for i in ib if i.get('source') == '中國古籍總目' for v in re.sub(r'^共 \d+ 個版本：', '', i.get('summary', '')).split('；') if v):
        return (p, d.get('id'), 'neg_nohold', strong)
    if strong == ['中國古籍總目'] and only_jiben(ib):
        return (p, d.get('id'), 'ok_ji', strong)
    return (p, d.get('id'), 'ok', strong)

def apply(args):
    p, strong, kind = args
    t = open(p, encoding='utf8').read(); d = json.loads(t)
    nl = '\n' if t.endswith('\n') else ''
    if json.dumps(d, ensure_ascii=False, indent=2) + nl != t:
        return p
    if kind == 'ok_ji':
        d['loss_status'] = 'partially_extant'
        d['loss_status_evidence'] = {'basis': f'{DATE} 据著录来源推定（未逐条覆核）：《中國古籍總目》所录版本全为辑佚丛书本，原书传本不存而赖辑本流传。'}
    else:
        d['loss_status'] = 'extant'
        d['loss_status_evidence'] = {'basis': f'{DATE} 据著录来源推定（未逐条覆核）：《{"》《".join(strong[:3])}》著录今存传本。'}
    open(p, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, indent=2) + nl)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--apply', action='store_true')
    ap.add_argument('--out', default='/mnt/project-files/佚书辑佚调研/存佚补标-20261217')
    ap.add_argument('--limit', type=int, default=0); ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    fs = sorted(glob.glob('Work/*/*/*/*.json'))
    with Pool(4) as P:
        R = [r for r in P.map(classify, fs, chunksize=3000) if r]
    c = collections.Counter(r[2] for r in R); print(c)
    ok = [r for r in R if r[2] in ('ok', 'ok_ji')]
    if a.limit:
        import random; random.Random(a.seed).shuffle(ok); ok = ok[:a.limit]
    os.makedirs(a.out, exist_ok=True)
    for kind in ('neg_att', 'neg_txt', 'neg_desc', 'neg_nohold'):
        with open(f'{a.out}/留置-{kind}.tsv', 'w', encoding='utf8') as f:
            for r in R:
                if r[2] == kind: f.write(f'{r[1]}\t{os.path.basename(r[0])}\t{"|".join(r[3])}\n')
    if a.apply:
        with Pool(4) as P: sk = [x for x in P.map(apply, [(r[0], r[3], r[2]) for r in ok], chunksize=2000) if x]
        print('skipped non-roundtrip', len(sk))
        print('applied', len(ok))
    else:
        print('would apply', len(ok))
