#!/usr/bin/env python3
"""schema-v2 build：源記錄 → `_build/`（頁面就緒條目＋分頁大列表＋樞紐表）。

依據 overview `F-數據結構/F2-3-build與派生字段.md` §一～§三（含兩則「補」：樞紐規則、卡片分類寫節點 id），
卡片欄位取 F4-2 §二（短鍵名），分頁大小以 F2-3 為準（每頁 200）。

    python3 build/build_derived.py                       # 正式庫（本倉）
    python3 build/build_derived.py --root ../book-index-draft --ref-root .   # 草稿庫，對方 id 由正式庫解析
    python3 build/build_derived.py --check-only          # 只校驗、不寫 _build/
    python3 build/build_derived.py --hub-check           # 加跑「改樞紐名只牽動幾個產物檔」自校驗

產物（不進 git）：
    _build/entry/<id>.json          源記錄＋全部 `_` 派生欄（舊 `_` 欄一律以重算值為準）
    _build/members/<cid>/<n>.json   叢編成員分頁（n 從 1 起，每頁 PAGE 項）
    _build/catalog/<wid>/<n>.json   志書著錄成員分頁
    _build/contents/<wid>/<n>.json  總集／別集篇目分頁（單篇 Work 之 collected_in 反查，按卷次、次序排）
    _build/related/<wid>/<n>.json   關聯超過 PAGE 者之餘頁
    _build/books/<wid>/<g>/<n>.json 版本超過 BOOK_GROUP 之 Work：按叢編分組的版本卡片分頁（g＝叢編 id，無叢編者為 _none）
    _build/lineage/<wid>.json       作品下版本圖（有承襲資料者）
    _build/_hubs.json               樞紐名稱表
    _build/stats.json               存活記錄計數（不含 merged_into 墓碑；首頁總數用）：
                                    {"work","work_by_subtype":{subtype:n},"book","collection","entity",
                                     "facsimile"（有影印的存活 Book 數：resources 有 types 含 image 者）,
                                     "holding"（館藏著錄條數：存活 Book 的 provenance 項總數）}
    _build/report.json              校驗報告（確定性，無時間戳）

性質：純函數、確定性（鍵排序、列表按固定鍵排序、緊湊 JSON），同源 → 逐字節同產物；
只寫有變的檔，刪掉不再產出的舊檔。校驗失敗退出碼 1。
"""
import argparse
import collections
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2common as V  # noqa: E402


_SITES = None


def _resource_sites():
    """schema/resource-sites.json：站點代號 → short_name（登記表，缺則空）。"""
    global _SITES
    if _SITES is None:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'schema', 'resource-sites.json')
        try:
            with open(f, encoding='utf-8') as fh:
                _SITES = {k: v['short_name'] for k, v in json.load(fh)['sites'].items() if v.get('short_name')}
        except OSError:
            _SITES = {}
    return _SITES
import names as N  # noqa: E402
import textindex as TX  # noqa: E402
import sealindex as SI  # noqa: E402

HUB = 200          # 被內聯引用超過此數者為樞紐：卡片只寫 id＋h:1，名稱進 _hubs.json（F4-2 §一 4）
PAGE = 200         # 分頁大小（F2-3 §二 Collection）
MEMBER_HEAD = 20   # 叢編記錄本身只帶前 20 項成員摘要（F2-3 §二）
BOOK_GROUP = 200   # Work 版本數超過此數：另出按叢編（Book 卡片 coll）分組的摘要 `_book_groups` 與分組分頁 books/（A41／A42 2026-11-11）
HUB_CHECK_MAX = 6  # 改樞紐名，牽動產物檔數上限（F4-4：2～4 檔）

DEFAULT_ROLE = '撰'
CONTRACT = 7       # _build/ 契約版本：2＝F6-5b 加專名派生欄與 dynasty_reign_keys／office_keys（overview#458，純增量）；
                   # 3＝Book／Collection 加 `_related`（related_books／related_collections 兩側並集，純增量）；
                   # 4＝Book 刪 `_siblings`／`_siblings_more`／`_siblings_total`（2026-11-03，非增量；S5-H）
                   # 5＝Book 卡片加 `coll`；Work 版本超 BOOK_GROUP 者加 `_book_groups` 與 books/ 分頁；
                   #   Book／Collection `_related` 帶原 relation 詞（如「同卷」，原一律 related）（2026-11-11，A41／A42）
                   # 6＝Work 加 `_contents` 與 contents/ 分頁（collected_in 反查的總集篇目）；Work 卡片加 `st`（subtype，book 不寫）
                   #   （純增量；2026-11-15 單篇詩文方案 A）
                   # 7＝加 stats.json（存活記錄計數，不含 merged_into 墓碑；純增量；2026-11-19 A41 首頁總數）


# ---------- 小工具 ----------
def jb(o):
    return (json.dumps(o, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n').encode('utf-8')


def clean(d, keep=('id',)):
    return {k: v for k, v in d.items() if k in keep or v not in (None, '', [], {}, False)}


def text(x):
    if isinstance(x, dict):
        return x.get('name') or x.get('text') or ''
    return x if isinstance(x, str) else ''


def num(x):
    if isinstance(x, dict):
        x = x.get('number')
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) and x else None


def juan_of(r):
    """卷数：先 juan_count，缺则 measures[] 里第一个 unit=='卷' 的项（計量合一，S2-N／S1-B1；与 bim entry_extractor._extract_juan_count、ui storage.ts 同序）。"""
    n = num(r.get('juan_count'))
    if n is not None:
        return n
    for m in r.get('measures') or []:
        if isinstance(m, dict) and m.get('unit') == '卷':
            n = num(m)
            if n is not None:
                return n
    return None


def derived_items(b):
    """Book 的「所出之本」邊（有向）：base_edition 中帶 relation 且有 book_id／hypothetical_id 的項（版本關係 06 稿）。
    無 relation 的 base_edition 項是純著錄、不成邊。回傳 [{ref, ref_type, relation, confidence}]。"""
    out, seen = [], set()
    for x in b.get('base_edition') or []:
        if not isinstance(x, dict) or not x.get('relation'):
            continue
        ref, rt = (x['hypothetical_id'], 'hypothetical') if x.get('hypothetical_id') else (x.get('book_id'), 'book')
        if ref and (ref, rt) not in seen:
            out.append({'ref': ref, 'ref_type': rt, 'relation': x['relation'], 'confidence': x.get('confidence')})
            seen.add((ref, rt))
    return out


def vol_key(v):
    """篇目排序用的卷次鍵：整數在前（數組取最小），字串其次，缺卷殿後。"""
    if isinstance(v, list):
        v = min((x for x in v if isinstance(x, int)), default=None)
    if isinstance(v, bool):
        v = None
    if isinstance(v, int):
        return (0, v, '')
    if isinstance(v, str) and v:
        return (1, 0, v)
    return (2, 0, '')


def related_items(b):
    """Book 的「非源流關聯」邊（無向）：related_books 中帶 relation 的對象項。
    無 relation 的對象只進 sym_view，不成圖邊。回傳 [{ref, ref_type, relation}]。"""
    out = []
    for x in b.get('related_books') or []:
        if isinstance(x, dict) and x.get('book_id') and x.get('relation'):
            out.append({'ref': x['book_id'], 'ref_type': None, 'relation': x['relation']})
    return out


def types_of(resources):
    out = set()
    for r in resources or []:
        if not isinstance(r, dict):
            continue
        ts = r.get('types')
        if isinstance(ts, list):
            out.update(t for t in ts if isinstance(t, str))
    return out        # 旧单值 resources[].type 已于数据中清零（2026-11-03 实测 0 条），不再兼容


def holder_of(b):
    """版本的藏处：先 current_location（舊），無則取 provenance[0].institution（S2-H，2026-11-03）。
    與 bim entry_extractor._extract_holder、ui storage.ts 同序。"""
    h = text(b.get('current_location'))
    if h:
        return h
    pv = b.get('provenance')
    if isinstance(pv, list) and pv and isinstance(pv[0], dict):
        inst = pv[0].get('institution')
        if isinstance(inst, str):
            return inst
    return ''


def sort_year(b):
    d = b.get('dating')
    if isinstance(d, dict):
        # 與 bim entry_extractor._extract_dating、ui storage.ts datingProjection 同序：先 year，後 year_range[0]
        if isinstance(d.get('year'), int) and not isinstance(d.get('year'), bool):
            return d['year']
        if isinstance(d.get('year_range'), list) and d['year_range'] and isinstance(d['year_range'][0], int):
            return d['year_range'][0]
    return None


def dating_text(b):
    d = b.get('dating')
    if isinstance(d, dict):
        return ' '.join(str(d[k]) for k in ('era', 'reign') if isinstance(d.get(k), (str, int)) and d.get(k))
    return ''


def pub_text(b):
    """卡片 pub：publication_info.year；Book 的年代並入 dating（S2-L）後取 dating.text／year／year_range（與遷移前等價）。"""
    pi = b.get('publication_info')
    if isinstance(pi, dict) and isinstance(pi.get('year'), (str, int)) and pi.get('year') != '':
        return pi['year']
    d = b.get('dating')
    if isinstance(d, dict):
        if isinstance(d.get('text'), str) and d['text']:
            return d['text']
        y = d.get('year')
        if isinstance(y, int) and not isinstance(y, bool):
            return str(y)
        r = d.get('year_range')
        if isinstance(r, list) and len(r) == 2 and all(isinstance(x, int) for x in r):
            return '%d-%d' % (r[0], r[1])
    return None


def first_dynasty(w):
    if isinstance(w.get('dynasty'), str) and w['dynasty']:
        return w['dynasty']
    for a in w.get('authors') or []:
        if isinstance(a, dict) and isinstance(a.get('dynasty'), str) and a['dynasty']:
            return a['dynasty']
    return None


def book_key(b):
    y = sort_year(b)
    return (0 if y is not None else 1, y if y is not None else 0, b['id'])


def contained(x):
    """contained_in 項 → (id, 附帶屬性)。"""
    i = V.ref_id(x)
    attrs = {}
    if isinstance(x, dict):
        for k_src, k_out in (('volume_index', 'vol'), ('sub_items', 'sub'), ('group', 'group'), ('section', 'section')):  # section：S2-I，項內部類優先於 Book.section
            if x.get(k_src) not in (None, '', []):
                attrs[k_out] = x[k_src]
        o = x.get('order')
        if isinstance(o, int) and not isinstance(o, bool) and o >= 1:      # 正式字段 contained_in[].order（S5-O，2026-11-04）
            attrs['ord'] = o
    return i, attrs


class Build:
    def __init__(self, recs, ref_recs=None, classification=None, promotions=None, hub=HUB, text_index=None):
        self.R = {t: {i: r.data for i, r in recs[t].items()} for t in V.TYPES}
        self.own = {t: set(self.R[t]) for t in V.TYPES}
        self.paths = {i: r.path for t in V.TYPES for i, r in recs[t].items()}
        if ref_recs:
            for t in V.TYPES:
                for i, r in ref_recs[t].items():
                    self.R[t].setdefault(i, r.data)
        self.cls = classification
        self.promotions = promotions or {}
        self.hub_threshold = hub
        self.dangling = collections.defaultdict(list)
        self.notes = collections.Counter()
        self._index()
        self._text_index(text_index)
        self.names = N.Names(self.R['Entity'], self.promotions, self.card)   # 專名派生與鍵表（F6-5b）

    # ---------- 反查圖（一次掃描） ----------
    def kind_of(self, i):
        for t in V.TYPES:
            if i in self.R[t]:
                return t
        return None

    def _dangle(self, field, src, tgt):
        if src in self.paths:          # 只報本倉記錄引出的懸空
            self.dangling[field].append([src, tgt])

    def _index(self):
        R = self.R
        self.books_of = collections.defaultdict(set)
        self.works_of = collections.defaultdict(dict)     # eid -> {wid: role}
        self.members = collections.defaultdict(dict)      # cid -> {(t,id): attrs}
        self.children = collections.defaultdict(set)
        self.catalog = collections.defaultdict(dict)      # 志書 wid -> {wid: entry}
        self.contents = collections.defaultdict(dict)     # 總集 wid -> {單篇 wid: (volume_index, order)}
        self.derived_by = collections.defaultdict(list)   # bid -> [(bid, relation)]
        self.edges = {}                                   # 規範邊 -> [notes]
        self.indeg = collections.Counter()

        for bid, b in R['Book'].items():
            wid = b.get('work_id')
            if isinstance(wid, str) and wid:
                if wid in R['Work']:
                    if not b.get('merged_into'):      # Book 墓碑不計入版本：不進 _books／_edition_count／nb
                        self.books_of[wid].add(bid)
                else:
                    self._dangle('Book.work_id', bid, wid)
            for x in b.get('contained_in') or []:
                cid, attrs = contained(x)
                if cid in R['Collection']:
                    self.members[cid].setdefault(('Book', bid), {}).update(attrs)
                elif cid:
                    self._dangle('Book.contained_in', bid, cid)
            for x in derived_items(b):
                if (x['ref_type'] or 'book') == 'book':
                    tgt = x['ref']
                    if tgt in R['Book']:
                        self.derived_by[tgt].append((bid, x['relation']))
                    elif tgt:
                        self._dangle('Book.base_edition', bid, tgt)
        for wid, w in R['Work'].items():
            for a in w.get('authors') or []:
                if isinstance(a, dict) and isinstance(a.get('entity_id'), str) and a['entity_id']:
                    eid = a['entity_id']
                    if eid in R['Entity']:
                        if wid not in self.works_of[eid] or not self.works_of[eid][wid]:
                            self.works_of[eid][wid] = a.get('role') or None
                    else:
                        self._dangle('Work.authors.entity_id', wid, eid)
            for x in w.get('contained_in') or []:
                cid, attrs = contained(x)
                if cid in R['Collection']:
                    self.members[cid].setdefault(('Work', wid), {}).update(attrs)
                elif cid:
                    self._dangle('Work.contained_in', wid, cid)
            for r in w.get('related_works') or []:
                tgt = V.rel_target(r)
                if not tgt:
                    continue
                if tgt not in R['Work'] and tgt not in R['Collection']:
                    self._dangle('Work.related_works', wid, tgt)
                    continue
                key = V.canon_edge(wid, tgt, r.get('relation'))
                self.edges.setdefault(key, []).append((key[0] == wid, r.get('note')))
                if r.get('relation') == 'collected_in' and tgt in R['Work'] and tgt != wid:
                    self.contents[tgt].setdefault(wid, (r.get('volume_index'), r.get('order')))
            for ib in w.get('indexed_by') or []:
                if isinstance(ib, dict) and isinstance(ib.get('source_bid'), str) and ib['source_bid']:
                    sb = ib['source_bid']
                    if sb in R['Work']:
                        self.catalog[sb].setdefault(wid, ib)
                    else:
                        self._dangle('Work.indexed_by.source_bid', wid, sb)
        for cid, c in R['Collection'].items():
            for x in c.get('contained_in') or []:
                p = V.ref_id(x)
                if p in R['Collection']:
                    self.children[p].add(cid)
                elif p:
                    self._dangle('Collection.contained_in', cid, p)
        # ----- 入度 → 樞紐 -----
        for wid, bs in self.books_of.items():
            self.indeg[wid] += len(bs)
        for eid, ws in self.works_of.items():
            self.indeg[eid] += len(ws)
        for cid, ms in self.members.items():
            self.indeg[cid] += len(ms)
        for (s, d, _rel) in self.edges:
            self.indeg[s] += 1
            self.indeg[d] += 1
        for sb, ms in self.catalog.items():
            self.indeg[sb] += len(ms)
        self.hubs = {i for i, n in self.indeg.items() if n > self.hub_threshold}
        # 成員側看到的所屬叢編
        self.colls_of = collections.defaultdict(dict)
        for cid, ms in self.members.items():
            for (t, i), attrs in ms.items():
                self.colls_of[i][cid] = attrs
        # 每條記錄看到的關聯（out＝本記錄存儲；in＝對方存儲）
        self.rel_view = collections.defaultdict(dict)
        for (s, d, rel), ns in sorted(self.edges.items()):
            # 規範側的 note 排前（遷移前兩側都寫時，以規範側為先）
            note = V.merge_notes([n for side, n in ns if side] + [n for side, n in ns if not side])
            # SCHEMA〈九〉：`direction` 為 out（本記錄存儲）／in（對方存儲；成對者取反向詞，對稱者仍 related）
            self.rel_view[s][(d, rel)] = ('out', note)
            inv = V.REVERSE_OF.get(rel, rel)
            self.rel_view[d].setdefault((s, inv), ('in', note))
        # Book.related_books、Collection.related_books／related_collections：對稱關係只存 id 較小一側
        #（SCHEMA〈一〉3），另一側由此補。值為 {對方 id: 'out'（本記錄存儲）／'in'（對方存儲）}。
        self.sym_view = collections.defaultdict(dict)
        for t in ('Book', 'Collection'):
            for i, r in sorted(self.R[t].items()):
                for f in ('related_books', 'related_collections'):
                    for o in r.get(f) or []:
                        rel = 'related'
                        if isinstance(o, dict):
                            rel = o.get('relation') if isinstance(o.get('relation'), str) and o['relation'] else rel
                            o = o.get('book_id')          # 對象項（06 稿）：{book_id, relation?, …}
                        if isinstance(o, str) and o != i and self.kind_of(o) in ('Book', 'Collection'):
                            # 對稱關係：兩側同詞（如「同卷」「綴合」）；已有具體詞時不被另一側的純 id 降級為 related
                            cur = self.sym_view[i].get(o)
                            if rel == 'related' and cur and cur[1] != 'related':
                                rel = cur[1]
                            self.sym_view[i][o] = ('out', rel)
                            back = self.sym_view[o].get(i)
                            if back is None:
                                self.sym_view[o][i] = ('in', rel)
                            elif back[1] == 'related' and rel != 'related':
                                self.sym_view[o][i] = (back[0], rel)

    # ---------- book-text 文本索引（工作包 C） ----------
    def _text_index(self, text_index):
        """text_index＝{id: [版本…]}（textindex.load）或 None。None＝保持舊行為（`_has_text`／`_has_collated`
        仍認源裡舊值）；給了就以 resources＋book-text 為唯一來源，源裡舊值不再算。
        id 沿 merged_into 解析到存活記錄；解析不了的悬空 id 記進 self.dangling_text_ids。"""
        self.ti = text_index
        self.txt_ok, self.col_ok = set(), set()
        self.dangling_text_ids = {}
        self.text_merged = 0
        if text_index is None:
            return
        for i, vs in sorted(text_index.items()):
            tgt = self.resolve_live(i)
            if tgt is None:
                self.dangling_text_ids[i] = '記錄不存在' if self.kind_of(i) is None else 'merged_into 成環或斷鏈'
                continue
            if tgt != i:
                self.text_merged += 1
            t, c = TX.flags(vs)
            if t:
                self.txt_ok.add(tgt)
            if c:
                self.col_ok.add(tgt)

    def resolve_live(self, i):
        """沿 merged_into 走到存活（非墓碑）的 Work／Book；斷鏈或成環→None。"""
        seen = set()
        while i not in seen:
            seen.add(i)
            t = self.kind_of(i)
            if t is None:
                return None
            m = self.R[t][i].get('merged_into')
            if not (isinstance(m, str) and m):
                return i
            i = m
        return None

    # ---------- 卡片（F4-2 §二） ----------
    def has(self, d, kind):
        """`_has_image`／`_has_text`／`_has_collated`：resources[].types；text／collated 另看 book-text；Work 另併其 Book。"""
        if kind in types_of(d.get('resources')):
            return True
        if self.ti is not None and kind in ('text', 'collated'):
            return d.get('id') in (self.txt_ok if kind == 'text' else self.col_ok)
        return False

    def put_has(self, v, computed):
        """`_has_image`／`_has_text`／`_has_collated`：resources（與 book-text，見 _text_index）推得者；＝假不寫。"""
        for kind, key in (('image', '_has_image'), ('text', '_has_text'), ('collated', '_has_collated')):
            if computed(kind):
                v[key] = True

    def work_has(self, wid, kind):
        w = self.R['Work'][wid]
        if self.has(w, kind):
            return True
        return any(self.has(self.R['Book'][b], kind) for b in self.books_of.get(wid, ()))

    def cls_of(self, wid):
        if self.cls is None:                  # 無 classification/ 目錄：卡片不帶分類
            return None
        rows = self.cls.get(wid)              # F2-3 補／F4-2：列表卡片的分類只寫節點 id，標籤由讀者查 tree.json
        return rows[0]['node'] if rows else None

    def book_card(self, bid):
        b = self.R['Book'][bid]
        lin = b.get('lineage') if isinstance(b.get('lineage'), dict) else {}
        frm = sorted({x['ref'] for x in derived_items(b) if (x['ref_type'] or 'book') == 'book'})
        return clean({
            'id': bid, 'title': b.get('title'), 'edition': b.get('edition'), 'etype': b.get('edition_type'),
            'dating': dating_text(b), 'y': sort_year(b), 'holder': holder_of(b),
            'juan': juan_of(b),
            'img': self.has(b, 'image'), 'txt': self.has(b, 'text'),
            'nres': len(b.get('resources') or []),
            'pub': pub_text(b),
            'meas': b.get('measure_info') if isinstance(b.get('measure_info'), str) else None,
            'from': frm, 'alias': lin.get('alias') if isinstance(lin.get('alias'), str) else None,
            'coll': self.coll_of(b),
        })

    def coll_of(self, b):
        """Book 卡片短鍵 coll：contained_in 中第一個可解析的 Collection id（網站版本表按叢編／藏地分組折疊用，A41 2026-11-11）。"""
        for x in b.get('contained_in') or []:
            cid = contained(x)[0]
            if cid in self.R['Collection']:
                return cid
        return None

    def work_card(self, wid):
        w = self.R['Work'][wid]
        return clean({
            'id': wid, 'title': w.get('title'), 'dyn': first_dynasty(w), 'juan': juan_of(w),
            'st': w.get('subtype') if w.get('subtype') not in (None, 'book') else None,
            'au': [a.get('name') for a in (w.get('authors') or [])[:3] if isinstance(a, dict) and a.get('name')],
            'cls': self.cls_of(wid), 'nb': len(self.books_of.get(wid, ())),
            'img': self.work_has(wid, 'image'),
            'txt': self.work_has(wid, 'text'),
        })

    def ent_card(self, eid):
        e = self.R['Entity'][eid]
        return clean({'id': eid, 'name': e.get('primary_name'), 'dyn': e.get('dynasty'),
                      'dates': e.get('dates') if isinstance(e.get('dates'), (str, dict)) else None})

    def coll_card(self, cid):
        return clean({'id': cid, 'title': self.R['Collection'][cid].get('title')})

    def card(self, i, maker, **extra):
        """樞紐只寫 id＋h:1；其餘照卡片。extra 是邊屬性（role、vol…），兩種都帶。"""
        c = {'id': i, 'h': 1} if i in self.hubs else maker(i)
        c.update({k: v for k, v in extra.items() if v not in (None, '', [])})
        return c

    def any_card(self, i):
        t = self.kind_of(i)
        if t == 'Work':
            return self.card(i, self.work_card)
        if t == 'Collection':
            return self.card(i, self.coll_card)
        return {'id': i}

    def sym_related(self, i):
        """Book／Collection 的 `_related`：對稱關係兩側並集，按 id 排序；卡片帶 `t` 與 `direction`。"""
        out = []
        for o, (direction, rel) in sorted(self.sym_view.get(i, {}).items()):
            t = self.kind_of(o)
            base = self.book_card(o) if t == 'Book' else self.card(o, self.coll_card)
            out.append(dict(base, t=t.lower(), relation=rel, direction=direction))
        return out

    # ---------- 各類產物 ----------
    def collections_of(self, d):
        """本記錄 contained_in 之序在前。"""
        out = []
        seen = set()
        for x in d.get('contained_in') or []:
            cid, attrs = contained(x)
            if cid in self.R['Collection'] and cid not in seen:
                seen.add(cid)
                out.append(self.card(cid, self.coll_card, **attrs))
        for cid, attrs in sorted(self.colls_of.get(d['id'], {}).items()):
            if cid not in seen:
                seen.add(cid)
                out.append(self.card(cid, self.coll_card, **attrs))
        return out

    def build_work(self, wid):
        R = self.R
        w = R['Work'][wid]
        v = self.strip(w, 'Work')
        books = sorted(self.books_of.get(wid, ()), key=lambda b: book_key(R['Book'][b]))
        v['_books'] = [self.book_card(b) for b in books]
        v['_edition_count'] = len(books)
        book_pages = {}
        if len(books) > BOOK_GROUP:
            v['_book_groups'], book_pages = self.book_groups(v['_books'])
        auth = []
        for a in w.get('authors') or []:
            if not isinstance(a, dict):
                continue
            eid = a.get('entity_id')
            base = clean({'name': a.get('name'), 'role': a.get('role'), 'dyn': a.get('dynasty')}, keep=())
            if eid in R['Entity']:
                c = {'id': eid, 'h': 1} if eid in self.hubs else self.ent_card(eid)
                c.update(base)
                auth.append(c)
            else:
                auth.append(base)
        v['_authors'] = auth
        cats, seen = [], set()
        for ib in w.get('indexed_by') or []:
            sb = ib.get('source_bid') if isinstance(ib, dict) else None
            if sb in R['Work'] and sb not in seen:
                seen.add(sb)
                c = {'bid': sb, 'h': 1} if sb in self.hubs else clean(
                    {'bid': sb, 'title': R['Work'][sb].get('title'), 'dyn': first_dynasty(R['Work'][sb])}, keep=('bid',))
                if isinstance(ib.get('section'), str) and ib['section']:
                    c['section'] = ib['section']
                cats.append(c)
        v['_catalogs'] = cats
        rel = []
        for (other, r), (direction, note) in self.rel_view.get(wid, {}).items():
            c = self.any_card(other)
            c.update(clean({'relation': r, 'direction': direction, 'note': note}, keep=()))
            rel.append(c)
        rel.sort(key=lambda c: (c['relation'], c['direction'], c['id']))
        pages = []
        if len(rel) > PAGE:
            pages = [rel[i:i + PAGE] for i in range(PAGE, len(rel), PAGE)]
            rel = rel[:PAGE]
        v['_related'] = rel
        if pages:
            v['_related_total'] = len(rel) + sum(len(p) for p in pages)
            v['_related_pages'] = len(pages) + 1
        v['_collections'] = self.collections_of(w)
        self.put_has(v, lambda kind: self.work_has(wid, kind))
        if self.cls is not None and self.cls.get(wid):
            v['_classifications'] = self.cls[wid]
        cat_pages = []
        if self.catalog.get(wid):
            ents = []
            for mid, ib in self.catalog[wid].items():
                ents.append(clean({'id': mid, 'h': 1 if mid in self.hubs else None,
                                   'title': None if mid in self.hubs else R['Work'][mid].get('title'),
                                   'section': ib.get('section') if isinstance(ib.get('section'), str) else None,
                                   'title_info': ib.get('title_info'), 'attested_status': ib.get('attested_status')}))
            ents.sort(key=lambda c: (c.get('section') or '', c['id']))
            cat_pages = [ents[i:i + PAGE] for i in range(0, len(ents), PAGE)]
            v['_member_catalog'] = {'total': len(ents), 'pages': len(cat_pages)}
        con_pages = []
        if self.contents.get(wid):
            ents = []
            for mid, (vol, order) in self.contents[wid].items():
                c = self.any_card(mid)
                c.update(clean({'vol': vol, 'ord': order}, keep=()))
                ents.append(c)
            ents.sort(key=lambda c: (vol_key(c.get('vol')), c.get('ord') or 10 ** 9, c['id']))
            con_pages = [ents[i:i + PAGE] for i in range(0, len(ents), PAGE)]
            v['_contents'] = {'total': len(ents), 'pages': len(con_pages)}
        v.update(self.names.dynasty_ref(first_dynasty(w)))   # `_dynasty_id`／`_dynasty_candidates`（F6-5b）
        if self.promotions.get(wid):
            v['promoted_to'] = self.promotions[wid]      # SCHEMA〈九〉：草稿記錄回填 promoted_to
        lineage = self.lineage_graph(wid, books)
        if lineage:
            v['_lineage_graph_ref'] = f'lineage/{wid}.json'
        return v, {'related': pages, 'catalog': cat_pages, 'contents': con_pages, 'lineage': lineage, 'books': book_pages}

    def book_groups(self, cards):
        """按 Book 卡片 coll 分組：摘要 [{叢編卡片…, g, n, pages}]（件數多者在前；無叢編者 g＝_none、排最後），
        與 {g: [頁…]}（每頁 PAGE 張卡片，組內沿用 _books 的年代序）。"""
        grp = collections.OrderedDict()
        for c in cards:
            grp.setdefault(c.get('coll') or '_none', []).append(c)
        summary, pages = [], {}
        for g, cs in sorted(grp.items(), key=lambda kv: (kv[0] == '_none', -len(kv[1]), kv[0])):
            pages[g] = [cs[i:i + PAGE] for i in range(0, len(cs), PAGE)]
            head = self.card(g, self.coll_card) if g != '_none' else {}
            summary.append(dict(head, g=g, n=len(cs), pages=len(pages[g])))
        return summary, pages

    def lineage_graph(self, wid, books):
        R = self.R
        edges = []
        for b in books:
            bk = R['Book'][b]
            for x in derived_items(bk):
                edges.append(clean({'from': x['ref'], 'to': b, 'rel': x['relation'],
                                    'ref_type': x['ref_type'], 'confidence': x['confidence']}, keep=('from', 'to')))
            for x in related_items(bk):
                edges.append(clean({'a': b, 'b': x['ref'], 'rel': x['relation'],
                                    'ref_type': x['ref_type']}, keep=('a', 'b')))
        if not edges:
            return None
        nodes = [self.book_card(b) for b in books]
        known = set(books)
        for e in edges:
            for k in ('from', 'b'):
                t = e.get(k)
                if t and t not in known and t in R['Book']:
                    known.add(t)
                    nodes.append(self.book_card(t))
        edges.sort(key=lambda e: json.dumps(e, sort_keys=True, ensure_ascii=False))
        return {'work_id': wid, 'nodes': nodes, 'edges': edges}

    def build_book(self, bid):
        R = self.R
        b = R['Book'][bid]
        v = self.strip(b, 'Book')
        wid = b.get('work_id')
        if wid in R['Work']:
            v['_work'] = self.card(wid, self.work_card)
        v['_collections'] = self.collections_of(b)
        if self.sym_view.get(bid):
            v['_related'] = self.sym_related(bid)
        refs = {}
        for x in derived_items(b) + related_items(b):
            t = x['ref']
            if t in R['Book']:
                refs[t] = clean({'title': R['Book'][t].get('title'), 'edition': R['Book'][t].get('edition')}, keep=())
        if refs:
            v['_lineage_refs'] = refs
        der = sorted(self.derived_by.get(bid, ()), key=lambda x: x[0])
        if der:
            v['_derived_by'] = [clean({'id': x, 'title': R['Book'][x].get('title'), 'edition': R['Book'][x].get('edition'),
                                       'rel': r}) for x, r in der]
        self.put_has(v, lambda kind: self.has(b, kind))
        if self.promotions.get(bid):
            v['promoted_to'] = self.promotions[bid]
        if wid in R['Work'] and self.has_lineage(wid):
            v['_lineage_graph_ref'] = f'lineage/{wid}.json'
        return v, {}

    def has_lineage(self, wid):
        if not hasattr(self, '_lin_cache'):
            self._lin_cache = {}
        if wid not in self._lin_cache:
            self._lin_cache[wid] = any(
                derived_items(self.R['Book'][b]) or related_items(self.R['Book'][b])
                for b in self.books_of.get(wid, ()))
        return self._lin_cache[wid]

    def build_collection(self, cid):
        R = self.R
        c = R['Collection'][cid]
        v = self.strip(c, 'Collection')
        cards = []
        for (t, i), attrs in self.members.get(cid, {}).items():
            base = self.book_card(i) if t == 'Book' else self.work_card(i)
            card = dict(base, t='book' if t == 'Book' else 'work')
            if t == 'Book' and isinstance(R['Book'][i].get('section'), str) and R['Book'][i]['section']:
                card['section'] = R['Book'][i]['section']
            card.update(attrs)
            cards.append(card)
        cards.sort(key=lambda x: (x['t'], 'ord' not in x, x.get('ord', 0), x['id']))
        pages = [cards[i:i + PAGE] for i in range(0, len(cards), PAGE)]
        if self.sym_view.get(cid):
            v['_related'] = self.sym_related(cid)
        v['_members'] = cards[:MEMBER_HEAD]
        v['_member_count'] = len(cards)
        v['_member_pages'] = len(pages)
        has_b = any(x['t'] == 'book' for x in cards)
        has_w = any(x['t'] == 'work' for x in cards)
        mt = 'mixed' if has_b and has_w else 'Book' if has_b else 'Work' if has_w else None
        if mt:
            v['_member_type'] = mt
        ch = sorted(self.children.get(cid, ()))
        if ch:
            v['_children'] = [self.card(x, self.coll_card) for x in ch]
        self.put_has(v, lambda kind: self.has(c, kind))
        return v, {'members': pages}

    def build_entity(self, eid):
        R = self.R
        v = self.strip(R['Entity'][eid], 'Entity')
        ws = []
        for wid, role in self.works_of.get(eid, {}).items():
            if not role:
                self.notes['Entity._works 缺 role（以「撰」補）'] += 1   # build_entity 只跑本倉記錄
            c = self.work_card(wid)
            c['work_id'] = c.pop('id')            # SCHEMA〈九〉：Entity._works 以 work_id 為鍵
            c['role'] = role or DEFAULT_ROLE
            ws.append(c)
        ws.sort(key=lambda c: (str(c['cls'] if isinstance(c.get('cls'), str) else (c.get('cls') or [''])[0] or ''),
                               c.get('title') or '', c['work_id']))
        v['_works'] = ws
        v.update(self.names.derive(eid, R['Entity'][eid]))
        return v, {}

    def strip(self, d, typ):
        """產物以源記錄為底；舊 `_` 派生欄一律丟掉重算（以生成值為準，SCHEMA 既有規矩）。"""
        out = {k: x for k, x in d.items() if not k.startswith('_')}
        res = out.get('resources')
        if isinstance(res, list) and any(isinstance(r, dict) and not r.get('short_name') for r in res):
            # 源記錄不再存與站點登記相同的 short_name（資源整理 R2）；產物按登記補回，下游讀法不變
            sites = _resource_sites()
            out['resources'] = [
                ({**r, 'short_name': sites[r['id']]}
                 if isinstance(r, dict) and not r.get('short_name') and r.get('id') in sites else r)
                for r in res]
        return out

    # ---------- 全量 ----------
    def iter_groups(self, ids=None):
        """逐 id 產生 {relpath: obj}（該 id 的 entry 與其分頁）。順序與 products() 相同；調用方寫完即丟，不攒全庫。"""
        builders = (('Work', self.build_work), ('Book', self.build_book),
                    ('Collection', self.build_collection), ('Entity', self.build_entity))
        for t, fn in builders:
            for i in sorted(self.own[t]):
                if ids is not None and i not in ids:
                    continue
                v, extra = fn(i)
                out = {f'entry/{i}.json': v}
                for n, pg in enumerate(extra.get('related') or [], start=2):
                    out[f'related/{i}/{n}.json'] = pg
                for n, pg in enumerate(extra.get('catalog') or [], start=1):
                    out[f'catalog/{i}/{n}.json'] = pg
                for n, pg in enumerate(extra.get('contents') or [], start=1):
                    out[f'contents/{i}/{n}.json'] = pg
                for n, pg in enumerate(extra.get('members') or [], start=1):
                    out[f'members/{i}/{n}.json'] = pg
                for g, pgs in (extra.get('books') or {}).items():
                    for n, pg in enumerate(pgs, start=1):
                        out[f'books/{i}/{g}/{n}.json'] = pg
                if extra.get('lineage'):
                    out[f'lineage/{i}.json'] = extra['lineage']
                yield out

    def hubs_product(self):
        hubs = {}
        for i in sorted(self.hubs):
            t = self.kind_of(i)
            x = self.R[t][i]
            hubs[i] = clean({'t': t[0].lower(), 'title': x.get('title') or x.get('primary_name'),
                             'dyn': first_dynasty(x) if t == 'Work' else x.get('dynasty')}, keep=('t',))
        return hubs

    def stats_product(self):
        """stats.json：本倉存活（非 merged_into 墓碑）記錄計數；Work 另按 subtype 分（缺省記 book）。"""
        live = {t: [self.R[t][i] for i in self.own[t] if not self.R[t][i].get('merged_into')] for t in V.TYPES}
        # 現代研究著作（subtype=modern_study）不是古籍，不進 work／work_by_subtype，另列 modern_study
        modern = [w for w in live['Work'] if w.get('subtype') == 'modern_study']
        ancient = [w for w in live['Work'] if w.get('subtype') != 'modern_study']
        by = collections.Counter(w.get('subtype') or 'book' for w in ancient)
        return {'work': len(ancient), 'work_by_subtype': dict(sorted(by.items())), 'modern_study': len(modern),
                'book': len(live['Book']), 'collection': len(live['Collection']), 'entity': len(live['Entity']),
                # 首頁進度數字（2026-12-06 Web）：有影印（resources 含 image 類型）的版本數；館藏著錄（provenance 項）條數
                'facsimile': sum(1 for x in live['Book'] if any(
                    isinstance(r, dict) and 'image' in (r.get('types') or []) for r in (x.get('resources') or []))),
                'holding': sum(len(x.get('provenance') or []) for x in live['Book'] if isinstance(x.get('provenance'), list))}

    def products(self, ids=None):
        """產生 {relpath: obj}。ids=None 為本倉全部。"""
        out = {}
        for g in self.iter_groups(ids):
            out.update(g)
        out['_hubs.json'] = self.hubs_product()
        if ids is None:
            out['stats.json'] = self.stats_product()
            out.update(self.names.products())
        return out


# ---------- index/（原 reindex.py／bim entry_extractor 併入；F2-3 §一、SCHEMA〈九〉） ----------
INDEX_FAMILY = {'Work': 'works', 'Book': 'books', 'Entity': 'entities', 'Collection': 'collections'}


def shard_of(i, n=16):
    """與 bim storage.shard_of、reindex.shard 同：h=h*31+ord(c)，取模 16。"""
    h = 0
    for c in i:
        h = ((h * 31) + ord(c)) & 0xFFFFFFFF
    return h % n


def _titles(raw):
    out = []
    for t in raw if isinstance(raw, list) else []:
        if isinstance(t, str) and t:
            out.append(t)
        elif isinstance(t, dict) and t.get('book_title'):
            out.append(t['book_title'])
    return out


ATTACHED_TYPE = '附刻'


def _titles_split(d):
    """Book 的「異名」與「附刻之書」分開（第 12 組 S2-T：attached_texts 併入 additional_titles）。
    additional_titles 的項是字符串（異名）或 {book_title, type:'附刻'}（附刻之書）。
    返回 (異名列表, 附刻列表)，各自保序、不去重（與舊產物逐字節一致）。與 bim entry_extractor.split_extra_titles 同口徑。"""
    attached = []
    aliases = []
    raw = d.get('additional_titles', [])
    for t in raw if isinstance(raw, list) else []:
        if isinstance(t, dict) and t.get('type') == ATTACHED_TYPE:
            if t.get('book_title'):
                attached.append(t['book_title'])
        else:
            aliases.extend(_titles([t]))
    return aliases, attached


def _res_flags(d):
    txt = img = False
    for r in d.get('resources') or [] if isinstance(d.get('resources'), list) else []:
        if not isinstance(r, dict):
            continue
        ts = r.get('types')
        if isinstance(ts, list) and ts:
            txt = txt or 'text' in ts
            img = img or 'image' in ts
    return txt, img


def index_entry(d, typ, rel_path, promoted_to=None, build=None):
    """逐字照 book_index_manager/entry_extractor.py（build_index_entry／build_entity_index_entry）。
    promoted_to：取 promotions.json（源記錄不帶）。
    build：給了且帶 text_index 時，`has_text`／`has_collated` 與 entry 的 `_has_text`／`_has_collated` 同口徑
    （Work 並其 Book、book-text、merged_into 解析），否則照舊只看本記錄 resources 與源裡舊值。"""
    pt = promoted_to
    if typ == 'Entity':
        ext = d.get('external_ids') or {}
        e = {'id': d.get('id'), 'type': 'entity', 'subtype': d.get('subtype', 'people'),
             'primary_name': d.get('primary_name', ''), 'path': rel_path}
        if d.get('dynasty'):
            e['dynasty'] = d['dynasty']
        dt = d.get('dates') if isinstance(d.get('dates'), dict) else {}
        for k, dk in (('birth_year', 'birth'), ('death_year', 'death')):
            v = dt.get(dk)
            if v is not None:
                e[k] = v
        if isinstance(ext, dict) and ext.get('cbdb_id') is not None:
            e['cbdb_id'] = ext['cbdb_id']
        if d.get('period'):
            e['period'] = d['period']
        if pt:
            e['promoted_to'] = pt
        if build is not None and e['subtype'] == 'people' and d.get('offices') and not d.get('merged_into'):
            e.update(build.names.office_index(d))   # 只有 build 才帶（要解並條、展開上位官職），bim entry_extractor 不出
        return e
    au = d.get('authors', [])
    a0 = {'name': '', 'dynasty': '', 'role': ''}
    if isinstance(au, list) and au:
        if isinstance(au[0], dict):
            a0 = {k: au[0].get(k, '') for k in a0}
        else:
            a0['name'] = str(au[0])
    elif isinstance(au, str):
        a0['name'] = au
    e = {'id': d.get('id'), 'title': d.get('title', '未命名'), 'type': typ, 'path': rel_path}
    if a0['name']:
        e['author'] = a0['name']
    dt = d.get('dating')
    if isinstance(dt, dict):
        if isinstance(dt.get('era'), str) and dt['era']:
            e['era'] = dt['era']
        y = dt.get('year')
        if isinstance(y, int) and not isinstance(y, bool):
            e['sort_year'] = y
        else:
            rng = dt.get('year_range')
            if isinstance(rng, list) and len(rng) == 2 and isinstance(rng[0], int):
                e['sort_year'] = rng[0]
    holder = holder_of(d) if typ == 'Book' else (lambda loc: loc.get('name', '') if isinstance(loc, dict) else loc if isinstance(loc, str) else '')(d.get('current_location'))
    if holder:
        e['holder'] = holder
    # 撰人朝代：第一个有朝代的作者优先，顶层 dynasty 兜底（overview#496 §六-1；与 bim entry_extractor、ui storage.ts 同）。
    # 注意 index 的 dynasty 是撰人朝代，卡片 dyn／_dynasty_id 取 first_dynasty（成书朝代优先），二者语义不同、不统一。
    dyn = next((a['dynasty'] for a in (au if isinstance(au, list) else [])
                if isinstance(a, dict) and isinstance(a.get('dynasty'), str) and a['dynasty']), '') \
        or d.get('dynasty') or ''
    if dyn:
        e['dynasty'] = dyn
    if a0['role']:
        e['role'] = a0['role']
    jn = int(juan_of(d) or 0)
    if jn:
        e['juan_count'] = jn
    if d.get('measure_info'):
        e['measure_info'] = d['measure_info']
    aliases, attached = _titles_split(d)
    if aliases:
        e['additional_titles'] = aliases
    if attached:
        e['attached_texts'] = attached
    txt, img = _res_flags(d)
    col = False                       # 源檔不再帶整理本標記；僅由 book-text 推（build.ts 給了才有）
    if build is not None and build.ti is not None:
        has = build.work_has if typ == 'Work' else (lambda _i, kind: build.has(d, kind))
        txt, col = has(d.get('id'), 'text'), has(d.get('id'), 'collated')
    if txt:
        e['has_text'] = True
    if img:
        e['has_image'] = True
    if col:
        e['has_collated'] = True          # 整理本標記：源欄（目錄總管 10-07 定保留），既有 index 帶此欄
    for k in ('edition', 'subtype', 'period', 'loss_status', 'original_title', 'work_id'):
        if d.get(k):
            e[k] = d[k]
    if pt:
        e['promoted_to'] = pt
    return e


def build_index(recs, promotions=None, build=None):
    """→ {'index/works/<h>.json': {...}, …, 'index/collections.json': {...}}（鍵按 id 排序）。"""
    promotions = promotions or {}
    out = {}
    for t in V.TYPES:
        fam = INDEX_FAMILY[t]
        for i in sorted(recs[t]):
            r = recs[t][i]
            rel = f'index/{fam}.json' if fam == 'collections' else f'index/{fam}/{shard_of(i):x}.json'
            out.setdefault(rel, {})[i] = index_entry(r.data, t, r.path.replace(os.sep, '/'), promotions.get(i), build)
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def index_file_content(root, rel, data):
    """→ (舊內容或 None, 新內容)：沿用該分片既有縮排與尾換行（bim write_shard 同法）。"""
    p = os.path.join(root, rel)
    indent, trailing = 2, False
    try:
        with open(p, encoding='utf-8') as f:
            raw = f.read()
        second = raw.split('\n', 2)[1] if raw.count('\n') >= 1 else ''
        st = second.lstrip(' ')
        if st and not st.startswith('}'):
            indent = len(second) - len(st) or 2
        trailing = raw.endswith('\n')
    except FileNotFoundError:
        raw = None
    return raw, json.dumps(data, ensure_ascii=False, indent=indent) + ('\n' if trailing else '')


def write_index(root, shards):
    """寫回倉內 index/，只寫有變的檔。"""
    n = 0
    for rel, data in shards.items():
        p = os.path.join(root, rel)
        raw, new = index_file_content(root, rel, data)
        if new != raw:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(new)
            n += 1
    return n


# ---------- 分類檔（F3-2；M4 之後才有） ----------
def load_classification(root):
    """讀 classification/（F3-2、SCHEMA〈八〉）→ ({work_id: [_classifications 項…]}, 問題清單, 舊式 classific.json)。
    問題清單即 `classify check`：①節點存在且未 retired ②（記錄存在由 run 查）③互斥分類法一部只出現一次
    ④成員檔名＝其 node。無 classification/ 回 (None, [], None)。"""
    base = os.path.join(root, 'classification')
    sp = os.path.join(base, 'schemes.json')
    if not os.path.exists(sp):
        return None, [], None
    schemes = json.load(open(sp, encoding='utf-8'))
    schemes = schemes.get('schemes', schemes) if isinstance(schemes, dict) else schemes
    schemes = sorted(schemes, key=lambda s: (not s.get('primary'), s['id']))
    out = collections.defaultdict(list)
    problems = []
    legacy = None
    for s in schemes:
        tree = json.load(open(os.path.join(base, s.get('tree') or f"{s['id']}/tree.json"), encoding='utf-8'))
        nodes = {n['id']: n for n in tree['nodes']}

        def path(nid):
            p = []
            while nid:
                p.append(nodes[nid]['label'])
                nid = nodes[nid].get('parent')
            return p[::-1]
        if s.get('primary'):
            parents = {n.get('parent') for n in tree['nodes']}
            legacy = [{f'cata_l{k + 1}': lab for k, lab in enumerate(path(n['id']))}
                      for n in tree['nodes'] if n['id'] not in parents and not n.get('retired')]
        seen = {}
        mdir = os.path.join(base, s['id'], 'members')
        for fn in sorted(os.listdir(mdir)) if os.path.isdir(mdir) else []:
            m = json.load(open(os.path.join(mdir, fn), encoding='utf-8'))
            node = m.get('node')
            if fn != f'{node}.json':
                problems.append(f'{s["id"]}/members/{fn}: 檔名與 node {node} 不符')
            if node not in nodes or nodes[node].get('retired'):
                problems.append(f'{s["id"]}/members/{fn}: 節點 {node} 不存在或已 retired')
                continue
            p = path(node)
            for row in m['members']:
                if s.get('exclusive') and row[0] in seen:
                    problems.append(f'{s["id"]}: {row[0]} 同在 {seen[row[0]]} 與 {node}（互斥分類法）')
                seen[row[0]] = node
                ls = (p + ['', '', '', ''])[:4]
                out[row[0]].append(clean({'scheme': s['id'], 'node': node, 'path': p, 'l1': ls[0], 'l2': ls[1],
                                          'l3': ls[2], 'l4': ls[3], 'source': row[1] if len(row) > 1 else None},
                                         keep=('scheme', 'node', 'path', 'l1', 'l2', 'l3', 'l4')))
    return dict(out), problems, legacy


def load_promotions(root):
    """`{草稿id: 正式id}`；整檔、分片（`promotions/`）兩種形狀都認（V.read_promotions_raw）。"""
    out = {}
    for k, v in V.read_promotions_raw(root).items():
        out[k] = v if isinstance(v, str) else (v.get('production_id') or v.get('to') or v.get('official_id') or v.get('id')) if isinstance(v, dict) else None
    return {k: v for k, v in out.items() if v}


def load_promotions_all(root, ref_roots=()):
    """promotions.json 2026-10-06 起只在正式庫根（overview#432）：草稿庫 build 時 root 下沒有，
    要從 --ref-root 取，否則草稿 index 的 promoted_to 全丟。root 自己的優先。"""
    out = {}
    for r in list(ref_roots)[::-1] + [root]:
        out.update(load_promotions(r))
    return out


# ---------- 校驗 ----------
def source_checks(recs):
    """源檔裡不該有的：任何 `_` 欄（派生欄只由 build 生成，源檔一律不許帶）。"""
    unknown = collections.Counter()
    unknown_where = []
    for t in V.TYPES:
        for i, r in recs[t].items():
            for k in r.data:
                if k.startswith('_'):
                    unknown[f'{t}.{k}'] += 1
                    if len(unknown_where) < 200:
                        unknown_where.append([i, k])
    return {'unknown_underscore_fields': dict(sorted(unknown.items())), 'unknown_underscore_where': unknown_where}


def self_checks(b, prods):
    """派生值自洽、卡片可解析、h:1 都在 _hubs、條數守恆。"""
    errs = []
    hubs = prods['_hubs.json']
    n_entries = sum(1 for k in prods if k.startswith('entry/'))
    n_src = sum(len(b.own[t]) for t in V.TYPES)
    if n_entries != n_src:
        errs.append(f'條數不守恒：源 {n_src}，entry {n_entries}')
    check_entries(b, prods, hubs, errs)
    return errs


def check_entries(b, prods, hubs, errs):
    """逐 entry 自洽校驗。prods 只需含這些 entry 及其分頁（按 id 分組給也行），hubs 為完整 _hubs.json。"""
    def chk_cards(where, cards, idk='id'):
        for c in cards:
            if c.get('h') == 1 and c[idk] not in hubs:
                errs.append(f'{where}: 樞紐 {c[idk]} 不在 _hubs.json')
            if b.kind_of(c[idk]) is None:
                errs.append(f'{where}: 卡片 {c[idk]} 無對應記錄')
    for k, v in prods.items():
        if not k.startswith('entry/'):
            continue
        i = k[6:-5]
        if '_books' in v and v['_edition_count'] != len(v['_books']):
            errs.append(f'{i}: _edition_count≠len(_books)')
        if '_book_groups' in v:
            tot = 0
            for gs in v['_book_groups']:
                pg = [prods.get(f'books/{i}/{gs["g"]}/{n}.json', []) for n in range(1, gs['pages'] + 1)]
                if sum(len(p) for p in pg) != gs['n']:
                    errs.append(f'{i}: 版本分組 {gs["g"]} 分頁合計≠n')
                tot += gs['n']
                for p in pg:
                    chk_cards(i, p)
            if tot != v['_edition_count']:
                errs.append(f'{i}: 版本分組合計≠_edition_count')
        if '_member_count' in v:
            pages = [prods.get(f'members/{i}/{n}.json', []) for n in range(1, v['_member_pages'] + 1)]
            if sum(len(p) for p in pages) != v['_member_count']:
                errs.append(f'{i}: 成員分頁合計≠_member_count')
            if v['_members'] != (pages[0][:MEMBER_HEAD] if pages else []):
                errs.append(f'{i}: _members 首段≠第 1 頁前段')
            for p in pages:
                chk_cards(i, p)
        if '_related_total' in v:
            tot = len(v['_related']) + sum(len(prods.get(f'related/{i}/{n}.json', []))
                                          for n in range(2, v['_related_pages'] + 1))
            if tot != v['_related_total']:
                errs.append(f'{i}: 關聯分頁合計≠_related_total')
        if '_member_catalog' in v:
            for n in range(1, v['_member_catalog']['pages'] + 1):
                chk_cards(i, prods.get(f'catalog/{i}/{n}.json', []))
            tot = sum(len(prods.get(f'catalog/{i}/{n}.json', [])) for n in range(1, v['_member_catalog']['pages'] + 1))
            if tot != v['_member_catalog']['total']:
                errs.append(f'{i}: 志書成員分頁合計≠total')
        if '_contents' in v:
            for n in range(1, v['_contents']['pages'] + 1):
                chk_cards(i, prods.get(f'contents/{i}/{n}.json', []))
            tot = sum(len(prods.get(f'contents/{i}/{n}.json', [])) for n in range(1, v['_contents']['pages'] + 1))
            if tot != v['_contents']['total']:
                errs.append(f'{i}: 篇目分頁合計≠_contents.total')
        for f in ('_related', '_collections', '_children', '_books'):
            chk_cards(i, v.get(f) or [])
        chk_cards(i, v.get('_works') or [], 'work_id')
        chk_cards(i, v.get('_catalogs') or [], 'bid')
        if '_work' in v:
            chk_cards(i, [v['_work']])
        for a in v.get('_authors') or []:
            if 'id' in a:
                chk_cards(i, [a])


def hub_check(b, prods, limit=HUB_CHECK_MAX):
    """每類取入度最大的樞紐，記憶體裡改名後重算，數產物變了幾個檔（F2-3 補：寫進自校驗）。"""
    base = {k: hashlib.sha256(jb(v)).hexdigest() for k, v in prods.items()}
    res = []
    for t, fld in (('Collection', 'title'), ('Work', 'title'), ('Entity', 'primary_name')):
        cand = [i for i in b.hubs if i in b.own[t]]
        if not cand:
            continue
        i = max(cand, key=lambda x: (b.indeg[x], x))
        rec = b.R[t][i]
        old = rec.get(fld)
        rec[fld] = (old or '') + '〔改名測試〕'
        try:
            new = b.products()
        finally:
            rec[fld] = old
        changed = sorted(k for k, v in new.items() if base.get(k) != hashlib.sha256(jb(v)).hexdigest())
        res.append({'type': t, 'id': i, 'indegree': b.indeg[i], 'changed': len(changed), 'files': changed[:10],
                    'ok': len(changed) <= limit})
    return res


# ---------- 寫出 ----------
class ProductSink:
    """按到達順序逐檔寫產物（內容沒變不寫），finish() 時清掉不在名單裡的舊檔。out_dir=None 只計數、不寫。"""

    def __init__(self, out_dir):
        self.out_dir = out_dir
        self.want = set()
        self.written = self.unchanged = 0
        self.files = self.entries = 0
        self.pages = {s: 0 for s in ('members', 'catalog', 'contents', 'related', 'lineage', 'books')}

    def put(self, rel, obj):
        self.files += 1
        if rel.startswith('entry/'):
            self.entries += 1
        for s in self.pages:
            if rel.startswith(s + '/'):
                self.pages[s] += 1
        if self.out_dir is None:
            return
        p = os.path.join(self.out_dir, rel)
        self.want.add(os.path.normpath(p))
        data = jb(obj)
        try:
            with open(p, 'rb') as f:
                if f.read() == data:
                    self.unchanged += 1
                    return
        except FileNotFoundError:
            os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(data)
        self.written += 1

    def finish(self):
        removed = 0
        for sub in ('entry', 'members', 'catalog', 'contents', 'related', 'lineage', 'books'):
            base = os.path.join(self.out_dir, sub)
            for dp, dns, fns in os.walk(base, topdown=False):
                for fn in fns:
                    p = os.path.normpath(os.path.join(dp, fn))
                    if p not in self.want:
                        os.remove(p)
                        removed += 1
                if dp != base and not os.listdir(dp):
                    os.rmdir(dp)
        return {'written': self.written, 'unchanged': self.unchanged, 'removed': removed}


def write_products(out_dir, prods):
    sink = ProductSink(out_dir)
    for rel, obj in prods.items():
        sink.put(rel, obj)
    return sink.finish()


def text_index_report(b, recs):
    """book-text 文本索引的接入報告；未給 text_index 時只標 enabled=False。
    counts＝推得的 `_has_text`／`_has_collated` 條數。"""
    if b.ti is None:
        return {'enabled': False}
    counts = {}
    for t in ('Work', 'Book'):
        counts[f'{t}._has_text'] = sum(1 for i in recs[t] if (b.work_has(i, 'text') if t == 'Work' else b.has(b.R[t][i], 'text')))
        counts[f'{t}._has_collated'] = sum(1 for i in recs[t] if (b.work_has(i, 'collated') if t == 'Work' else b.has(b.R[t][i], 'collated')))
    return {'enabled': True, 'ids': len(b.ti), 'merged_resolved': b.text_merged,
            'dangling': len(b.dangling_text_ids), 'counts': counts}


def _mem(tag):
    """BUILD_MEM_TRACE=1 时在 stderr 打各阶段的峰值 RSS（MB），查内存用。"""
    if os.environ.get('BUILD_MEM_TRACE'):
        import resource
        print(f'MEM {tag} {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB', file=sys.stderr)


def load_db(dsn):
    """四類記錄改從目錄庫讀（bim `book_index_manager.db`，庫由 `db build` 從本倉建）。回傳形同 V.load_repo；
    庫裡沒有旁檔，sidecars 為空。"""
    from book_index_manager.db.build import read_records
    recs = {t: {} for t in V.TYPES}
    for t, got in read_records(dsn).items():
        for i, (rel, d) in got.items():
            recs[t][i] = V.Record(t, rel.replace('/', os.sep), d, None, None)
    return recs, [], []


def run(root, ref_roots=(), out_dir=None, check_only=False, do_hub_check=False, hub=HUB, quiet=False,
        write_repo_index=False, text_index=None, stream=False, from_db=None):
    """stream=True：逐 id 生成、校驗、寫盤，不攒全庫產物字典（CI 內存峰值降一大截）；輸出與 stream=False 逐字節相同，
    返回的 prods 為 None。--hub-check 要全量重算比對，仍走非流式。"""
    recs, sidecars, problems = load_db(from_db) if from_db else V.load_repo(root)
    _mem('load_repo')
    ref = None
    for rr in ref_roots:
        r2, _, _ = V.load_repo(rr)
        if ref is None:
            ref = r2
        else:
            for t in V.TYPES:
                for k, x in r2[t].items():
                    ref[t].setdefault(k, x)
    cls, cls_problems, legacy_vocab = load_classification(root)
    b = Build(recs, ref, cls, load_promotions_all(root, ref_roots), hub=hub, text_index=text_index)
    _mem('Build init')
    stream = stream and not do_hub_check
    sink = None
    if stream:
        if not check_only:
            out_dir = out_dir or os.path.join(root, '_build')
            os.makedirs(out_dir, exist_ok=True)
        sink = ProductSink(None if check_only else out_dir)
        hubs = b.hubs_product()
        errs = []
        for g in b.iter_groups():
            check_entries(b, g, hubs, errs)
            for rel, obj in g.items():
                sink.put(rel, obj)
            del g
        sink.put('_hubs.json', hubs)
        sink.put('stats.json', b.stats_product())
        for rel, obj in b.names.products().items():
            sink.put(rel, obj)
        if legacy_vocab is not None:
            sink.put('classific.json', legacy_vocab)
        n_src = sum(len(b.own[t]) for t in V.TYPES)
        if sink.entries != n_src:
            errs.append(f'條數不守恒：源 {n_src}，entry {sink.entries}')
        prods = None
    else:
        prods = b.products()
        if legacy_vocab is not None:
            prods['classific.json'] = legacy_vocab      # F3-2 §六⑤：舊詞表改為 tree.json 的生成物，供舊讀者
    if cls is not None:
        for wid in sorted(cls):
            if b.kind_of(wid) != 'Work':
                cls_problems.append(f'成員行 {wid} 不是本倉（或參照倉）的 Work')
    _mem('products+write')
    src = source_checks(recs)
    if not stream:
        errs = self_checks(b, prods)
    report = {
        'contract': CONTRACT,
        'root': os.path.basename(os.path.abspath(root)),
        'records': {t: len(recs[t]) for t in V.TYPES},
        'entries': sink.entries if stream else sum(1 for k in prods if k.startswith('entry/')),
        'files_total': sink.files if stream else len(prods),
        'pages': dict(sink.pages) if stream else {s: sum(1 for k in prods if k.startswith(s + '/')) for s in ('members', 'catalog', 'contents', 'related', 'lineage', 'books')},
        'hubs': len(b.hubs), 'hub_threshold': hub,
        'sidecars_ignored': sidecars,
        'load_problems': problems,
        'dangling': {k: {'count': len(v), 'sample': sorted(v)[:50]} for k, v in sorted(b.dangling.items())},
        'source_fields': src,
        'notes': dict(sorted(b.notes.items())),
        'text_index': text_index_report(b, recs),
        'dangling_text_ids': dict(sorted(b.dangling_text_ids.items())),
        'self_check_errors': errs[:200], 'self_check_error_count': len(errs),
        'classification': None if cls is None else {'works': len(cls), 'problems': cls_problems[:200],
                                                    'problem_count': len(cls_problems)},
    }
    if do_hub_check:
        report['hub_check'] = hub_check(b, prods)
    fatal = []
    if errs:
        fatal.append(f'自洽校驗 {len(errs)} 項失敗')
    if problems:
        fatal.append(f'讀檔問題 {len(problems)} 項')
    if cls_problems:
        fatal.append(f'分類檔校驗 {len(cls_problems)} 項失敗')
    if src['unknown_underscore_fields']:
        fatal.append('源檔含非舊有之 `_` 欄：' + ', '.join(src['unknown_underscore_fields']))
    if do_hub_check and not all(x['ok'] for x in report['hub_check']):
        fatal.append('改樞紐名牽動產物檔超過上限')
    report['fatal'] = fatal   # 之後 index 校驗還會往裡加
    shards = build_index(recs, load_promotions_all(root, ref_roots), b)
    n_idx = sum(len(v) for v in shards.values())
    report['index'] = {'files': len(shards), 'entries': n_idx}
    if n_idx != report['entries']:
        fatal.append(f'index 條數不守恒：記錄 {report["entries"]}，index {n_idx}')
    _mem('build_index')
    seal_m, seal_p, seal_st = SI.derive(((i, b.R['Book'][i]) for i in sorted(b.own['Book'])), b.R['Entity'])
    seal_files = SI.files(seal_m, seal_p)
    report['index']['seals'] = {
        'seals': len(seal_m), 'books_marked': sum(x['count'] for x in seal_m.values()), 'pages': len(seal_p),
        'ignored_marks': seal_st['ignored_marks'],
        'reconcile_appears_in': SI.reconcile(b.R['Entity'], seal_m, seal_p),
    }
    for sid, x in seal_m.items():       # 自洽：count＝各頁 Book id 之和，頁內升序、不重
        got = [i for k in range(1, x['pages'] + 1) for i in seal_p[f'{SI.PAGE_DIR}/{sid}/{k}.json']['books']]
        if len(got) != x['count'] or got != sorted(set(got)):
            fatal.append(f'印章反查表自洽失敗：{sid}')
    _mem('seal')
    if not check_only:
        out_dir = out_dir or os.path.join(root, '_build')
        os.makedirs(out_dir, exist_ok=True)
        report['write'] = sink.finish() if stream else write_products(out_dir, prods)
        report['write']['index_files_written'] = write_index(out_dir, shards)
        report['write']['seal_files_written'], report['write']['seal_files_removed'] = SI.write(out_dir, seal_files)
        if write_repo_index:                  # 已廢：index/（含印章表）2026-11-03 起不進倉，只寫 <out>/index/
            print('警告：--write-index 已廢（倉內不再提交 index/），本次只寫 <out>/index/', file=sys.stderr)
        with open(os.path.join(out_dir, 'report.json'), 'w', encoding='utf-8') as f:
            json.dump({k: v for k, v in report.items() if k != 'write'}, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write('\n')
    if not quiet:
        brief = {k: report[k] for k in ('records', 'entries', 'files_total', 'pages', 'hubs', 'notes', 'index',
                                       'self_check_error_count', 'fatal')}
        brief['dangling'] = {k: v['count'] for k, v in report['dangling'].items()}
        brief['source_fields'] = {k: v for k, v in src.items() if k != 'unknown_underscore_where'}
        if 'write' in report:
            brief['write'] = report['write']
        if 'hub_check' in report:
            brief['hub_check'] = [{k: x[k] for k in ('type', 'id', 'indegree', 'changed', 'ok')} for x in report['hub_check']]
        print(json.dumps(brief, ensure_ascii=False, indent=1))
    return report, prods


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    help='數據倉根（預設本倉）')
    ap.add_argument('--ref-root', action='append', default=[],
                    help='只讀參照倉（草稿庫 build 時指正式庫，解析指向正式記錄的 id）')
    ap.add_argument('--out', help='輸出目錄（預設 <root>/_build）')
    ap.add_argument('--check-only', action='store_true', help='只校驗，不寫產物')
    ap.add_argument('--strict', action='store_true', help='已無作用（現恆嚴格），保留以免舊命令報錯')
    ap.add_argument('--hub-check', action='store_true', help='加跑改樞紐名牽動檔數自校驗（多一次全量重算）')
    ap.add_argument('--hub', type=int, default=HUB, help=f'樞紐閾值（預設 {HUB}）')
    ap.add_argument('--text-index', metavar='DIR', required=True,
                    help='book-text 的 index/texts 目錄；`_has_text`／`_has_collated` 與 index 的 has_text／has_collated '
                         '由 resources＋book-text 推（源裡舊值不再算）')
    ap.add_argument('--write-index', action='store_true',
                    help='【已廢，不再寫倉內】index/ 2026-11-03 起不進倉，只寫 <out>/index/；保留此旗標只為舊腳本不報錯')
    ap.add_argument('--from-db', metavar='DSN',
                    help='四類記錄從目錄庫讀（先 `python -m book_index_manager.db build`）；分類、升格表等仍讀 --root')
    a = ap.parse_args(argv)
    ti = TX.load(a.text_index)
    report, _ = run(a.root, a.ref_root, a.out, a.check_only, a.hub_check, a.hub,
                    write_repo_index=a.write_index, text_index=ti, stream=True, from_db=a.from_db)
    if report['fatal']:
        print('FAIL: ' + '；'.join(report['fatal']), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
