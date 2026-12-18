#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用一手出处（全國古籍普查登記基本數據庫、國圖讀者雲、KORCIS 等）核正 #3451 新建的三國志版本 Book。
用法：apply.py [--apply]。provenance 改写为一手著录（source=普查編號／書目頁），查不到一手者去掉 provenance、ai_note 標「待核」。"""
import glob, json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); BI = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, HERE)
import match, spec
APPLY = '--apply' in sys.argv; TODAY = '2026-12-18'
PU = '全國古籍普查登記基本數據庫 普查編號 '
books = {}
for p in glob.iglob(BI + '/Book/*/*/*/*-三國志*.json'):
    d = json.load(open(p, encoding='utf-8'))
    if d.get('work_id') == 'd59f282rkphc' and '知乎周旭' in (d.get('ai_note') or '') and not d.get('merged_into'): books[d['edition']] = (p, d)
assert len(books) == 50, len(books)
def yearkey(ed):
    m = re.search(r'(光緒|同治|咸豐|嘉慶|乾隆|萬曆|崇禎)([一二三四五六七八九十]+)年', ed)
    return m.group(0) + '（' if m else None
def ntype(s):
    for k, v in (('石印', '石印本'), ('鉛印', '鉛印本'), ('縮印', '石印本'), ('影印', '影印本'), ('刻', '刻本')):
        if k in s: return v
    return None
report = []
def save(p, d, note, prov, etype=None):
    d['ai_note'] = note
    if prov is None: d.pop('provenance', None)
    else: d['provenance'] = prov
    if etype: d['edition_type'] = etype
    d.pop('revision', None); d.pop('revised_at', None); d['revision'] = '1.1.0'; d['revised_at'] = TODAY
    if APPLY: open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
done = set()
for ed, rx in spec.S.items():
    p, d = books[ed]; yk = yearkey(ed)
    rows = [x for x in match.P if re.search(rx, x['title'] + ' ' + x['edition'])]
    if yk and ed.startswith('清光緒'): rows = [x for x in rows if yk in x['edition']] or rows
    seen = set(); prov = []
    for x in rows:
        if x['pid'] in seen: continue
        seen.add(x['pid'])
        notes = '；'.join(s for s in (x['vol'] + '册', x['callno'] and '', x['notes']) if s)
        e = {'institution': x['inst'], 'source': PU + x['pid']}
        if x['callno']: e['call_number'] = x['callno']
        e['notes'] = notes
        prov.append(e)
    if not prov:
        report.append((ed, 0, '无命中')); continue
    c = collections.Counter(ntype(x['edition']) for x in rows if ntype(x['edition']))
    etype = c.most_common(1)[0][0] if c else None
    eds = collections.Counter(x['edition'] for x in rows).most_common(2)
    note = '據全國古籍普查登記基本數據庫（gjpc.nlc.cn）一手著錄核定：共 %d 條普查記錄（普查編號見 provenance；憑題名「三國志」＋版本詞檢索，取版本與年份相符者）。普查著錄之版本項：%s。' % (len(prov), '；'.join('「%s」×%d' % (k, v) for k, v in eds))
    note += '此條原據知乎周旭《三國志》版本列表（2026-11-08）發現，現以普查庫一手著錄為準。'
    if etype != ntype(ed): note += '普查著錄的版式類型分歧（多數為%s），本條題名保持原樣。' % etype; etype = None
    save(p, d, note, prov, etype); done.add(ed); report.append((ed, len(prov), etype))
# —— 逐條：有一手書目頁者
def put(ed, prov, note, etype=None, extra=None):
    p, d = books[ed]
    if extra: d.update(extra)
    save(p, d, note, prov, etype); done.add(ed); report.append((ed, len(prov or []), '手工'))
put('南宋寧宗建陽刊本',
    [{'institution': '日本宮內廳書陵部', 'call_number': '401･87', 'notes': '六十五卷二十五冊；卷一至三市野迷庵鈔配吳氏西爽堂刻本；紅葉山文庫舊藏', 'source': '宮內廳書陵部収蔵漢籍集覧 https://db2.sido.keio.ac.jp/kanseki/bib_detail?bibid=006754'},
     {'institution': '國家圖書館', 'call_number': '善本書號17851', 'notes': '存三卷（卷十六至十八）；十行十八字，小字雙行二十三字，黑口，四周雙邊；著錄為「宋[960-1279]刻本」', 'source': '中華古籍資源庫（國圖讀者雲） http://read.nlc.cn/allSearch/searchDetail?searchType=10024&showType=1&indexName=data_892&fid=412004000356'}],
    '一手著錄：書陵部目錄著錄「[南宋]刊，卷1至3市野迷庵鈔配呉氏西爽堂刻本」，國圖著錄「宋刻本，存3卷（16～18）」，兩館目錄均未寫「建陽」「寧宗」。「南宋寧宗建陽刊本（舊稱紹熙本）」之定名據劉奉文《〈三國志〉版本的諸問題研究》（經知乎周旭列表轉述），本條未見該論文原文，定名待核。')
put('清抄本', [{'institution': '國家圖書館', 'call_number': '善本書號11280', 'notes': '存三十二卷（卷一至二、九至十二、十五至三十、五十三至五十五、五十九至六十五）；目錄卷一至二配另一清抄本；九行十六字，小字雙行二十字，細黑口，左右雙邊；十三冊', 'source': '中華古籍資源庫（國圖讀者雲） http://read.nlc.cn/allSearch/searchDetail?searchType=10024&showType=1&indexName=data_892&fid=411999019954'}],
    '一手著錄：國圖讀者雲書目頁（善本書號11280，「清[1644-1911]抄本」）。原據知乎周旭列表發現。')
put('民國五年上海商務印書館影印武英殿本', [{'institution': '國家圖書館', 'call_number': 'SBYL 20066:87-100', 'notes': '日本永青文庫捐贈，現藏國家圖書館；十行二十一字，細黑口，左右雙邊，單魚尾；叢編項：二十四史', 'source': '中華古籍資源庫（國圖讀者雲） http://read.nlc.cn/allSearch/searchDetail?searchType=85&showType=1&indexName=data_016&fid=HWRB201817004'}],
    '一手著錄：國圖讀者雲書目頁，版本項「影印本 清乾隆武英殿本」，出版項「上海商務印書館 民國五年[1916]」；永青文庫舊藏，現藏國家圖書館（修正 #3451 誤記為日本永青文庫）。')
put('民國十二年中華書局印清光緒十八年武林竹簡齋影殿本', [{'institution': '韓國國立中央圖書館', 'call_number': '古2233-4', 'notes': '65卷4冊；26.5×15.3cm；刊記：清光緒十八年壬辰（1892）武林竹簡齋影殿本，中華民國十有二年（1923）上海中華書局印行', 'source': '韓國古文獻綜合目錄 https://www.nl.go.kr/korcis/search/searchResultDetail.do?searchMenuId=SIMPLE&vdkvgwkey=101177059'}],
    '一手著錄：KORCIS（韓國古文獻綜合目錄）著錄版式為「石版本（中國）」，上海，1923；#3451 原標影印本，據此改為石印本。', '石印本')
# 待核：无一手出处者，去掉 provenance
for ed in books:
    if ed in done: continue
    p, d = books[ed]; old = d.get('provenance') or []
    where = '、'.join(x['institution'] for x in old)
    note = '【待核一手出處】本條版本名與藏地僅見於知乎周旭《三國志》版本列表（2026-11-08），尚未在館藏目錄或普查庫查到一手著錄；原轉錄藏地：%s。查到一手著錄後補 provenance。' % (where or '無')
    old_note = d.get('ai_note') or ''
    m = re.search(r'備註：[^。]*。', old_note)
    if m: note += m.group(0)
    save(p, d, note, None); report.append((ed, 0, '待核'))
for r in report: print(*r)
print(len(report))
