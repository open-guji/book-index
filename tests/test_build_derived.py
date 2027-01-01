"""build/build_derived.py：確定性、樞紐規則、分頁、關係展開、自帶校驗（schema-v2，overview#459）。"""
import json
import os
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / 'build'))
sys.path.insert(0, str(ROOT / 'tests'))
import build_derived as BD  # noqa: E402
import v2sample as S  # noqa: E402


@pytest.fixture
def repo(tmp_path):
    return S.make(str(tmp_path / 'repo'))


def run(root, **kw):
    kw.setdefault('quiet', True)
    return BD.run(root, **kw)


def entry(out, i):
    return json.load(open(os.path.join(out, 'entry', f'{i}.json'), encoding='utf-8'))


def tree_bytes(out):
    got = {}
    for dp, _, fns in os.walk(out):
        for fn in fns:
            p = os.path.join(dp, fn)
            got[os.path.relpath(p, out)] = open(p, 'rb').read()
    return got


def test_deterministic_and_rerun_writes_nothing(repo, tmp_path):
    a, b = str(tmp_path / 'a'), str(tmp_path / 'b')
    r1, _ = run(repo, out_dir=a)
    run(repo, out_dir=b)
    assert tree_bytes(a) == tree_bytes(b)
    r3, _ = run(repo, out_dir=a)
    assert r3['write']['written'] == 0 and r3['write']['removed'] == 0
    assert r1['fatal'] == []


def test_stale_products_removed(repo, tmp_path):
    out = str(tmp_path / 'o')
    run(repo, out_dir=out)
    os.remove(S.path(repo, 'Book', S.B3))
    r, _ = run(repo, out_dir=out)
    assert not os.path.exists(os.path.join(out, 'entry', f'{S.B3}.json'))
    assert r['write']['removed'] >= 1


def test_count_conservation_and_sidecar_ignored(repo):
    r, prods = run(repo, check_only=True)
    assert r['entries'] == sum(r['records'].values()) == 10
    assert any(p.endswith('volume_book_mapping.json') for p in r['sidecars_ignored'])


def test_reverse_derived_from_canonical_side(repo):
    _, P = run(repo, check_only=True)
    w1 = P[f'entry/{S.W1}.json']
    assert [b['id'] for b in w1['_books']] == [S.B1, S.B2]          # 按年代
    assert w1['_edition_count'] == 2
    assert [b.get('coll') for b in w1['_books']] == [S.C1, None]   # coll：第一個可解析的 contained_in 叢編
    rel = {(x['id'], x['relation'], x['direction']) for x in w1['_related']}
    assert (S.W2, 'has_part', 'in') in rel                          # 兩側都寫 → 去重後一條
    assert (S.W3, 'studied_by', 'in') in rel                        # 只有反向形 → 照樣展開
    assert (S.W4, 'related', 'out') in rel                         # 對稱：小 id 側為 out
    note = [x for x in w1['_related'] if x['id'] == S.W2][0]['note']
    assert note == '乙側說；甲側說'                                    # 規範側 note 在前，簡單拼接
    w2 = P[f'entry/{S.W2}.json']
    assert {(x['id'], x['relation'], x['direction']) for x in w2['_related']} == {(S.W1, 'part_of', 'out')}
    w4 = P[f'entry/{S.W4}.json']
    assert (S.W3, 'studied_by', 'in') in {(x['id'], x['relation'], x['direction']) for x in w4['_related']}   # commentary_on→studies
    assert (S.W1, 'related', 'in') in {(x['id'], x['relation'], x['direction']) for x in w4['_related']}
    c = P[f'entry/{S.C1}.json']
    assert c['_member_count'] == 3 and c['_member_type'] == 'mixed'
    assert {(x['t'], x['id']) for x in P[f'members/{S.C1}/1.json']} == {('book', S.B1), ('book', S.B3), ('work', S.W2)}
    b3 = P[f'entry/{S.B3}.json']
    assert [x['id'] for x in b3['_collections']] == [S.C1]           # 叢編側獨有也反映到成員
    e = P[f'entry/{S.E1}.json']
    assert {(x['work_id'], x['role']) for x in e['_works']} == {(S.W1, '撰'), (S.W2, '注')}
    assert P[f'entry/{S.B1}.json']['_derived_by'][0]['id'] == S.B2
    assert P[f'entry/{S.B2}.json']['_lineage_refs'][S.B1]['title'] == '甲書宋本'
    assert P[f'lineage/{S.W1}.json']['edges'] == [{'from': S.B1, 'to': S.B2, 'rel': '翻刻', 'ref_type': 'book'}]
    w5 = P[f'entry/{S.W5}.json']
    assert w5['_member_catalog'] == {'total': 1, 'pages': 1}
    assert P[f'catalog/{S.W5}/1.json'][0]['id'] == S.W4
    assert P[f'entry/{S.W4}.json']['_catalogs'] == [{'bid': S.W5, 'title': '某志', 'section': '經部'}]


def test_member_count_and_has_image_derived(repo):
    _, P = run(repo, check_only=True)
    assert P[f'entry/{S.C1}.json']['_member_count'] == 3
    assert P[f'entry/{S.W1}.json']['_has_image'] is True


def test_hub_cards_and_rename_spread(repo):
    b = BD.Build(*_load(repo), hub=1)
    P = b.products()
    assert S.W1 in b.hubs and S.C1 in b.hubs
    assert P[f'entry/{S.B1}.json']['_work'] == {'id': S.W1, 'h': 1}
    assert P[f'entry/{S.B1}.json']['_collections'][0] == {'id': S.C1, 'h': 1, 'vol': 3}
    assert P['_hubs.json'][S.W1]['title'] == '甲書'
    res = BD.hub_check(b, P, limit=3)
    # 改樞紐名只牽動 _hubs＋自己＋（Work 時）作者人物頁的作品卡——同 F4-4 實測（國史經籍志 4 檔）
    assert res and all(x['ok'] for x in res), res
    assert {x['type']: x['changed'] for x in res} == {'Collection': 2, 'Work': 3, 'Entity': 2}


def test_pagination(repo, monkeypatch):
    monkeypatch.setattr(BD, 'PAGE', 2)
    monkeypatch.setattr(BD, 'MEMBER_HEAD', 1)
    _, P = run(repo, check_only=True)
    c = P[f'entry/{S.C1}.json']
    assert c['_member_pages'] == 2 and len(c['_members']) == 1
    assert len(P[f'members/{S.C1}/1.json']) == 2 and len(P[f'members/{S.C1}/2.json']) == 1
    w1 = P[f'entry/{S.W1}.json']
    assert w1['_related_total'] == 3 and len(w1['_related']) == 2
    assert len(P[f'related/{S.W1}/2.json']) == 1


def test_validation_unknown_underscore_and_dangling(repo):
    d = S.read(repo, 'Work', S.W2)
    d['_foo'] = 1
    d['related_works'].append({'id': 'w9999999999', 'relation': 'related'})
    S.put(repo, 'Work', d)
    r, _ = run(repo, check_only=True)
    assert any('_foo' in f for f in r['fatal'])
    assert r['dangling']['Work.related_works']['sample'] == [[S.W2, 'w9999999999']]
    assert r['source_fields']['unknown_underscore_fields'] == {'Work._foo': 1}


def test_ref_root_resolves_external_ids(repo, tmp_path):
    draft = str(tmp_path / 'draft')
    S.put(draft, 'Book', {'id': 'd000000001', 'type': 'book', 'title': '草稿本', 'work_id': S.W1})
    r, P = run(draft, ref_roots=[repo], check_only=True)
    assert r['dangling'] == {} and r['entries'] == 1
    assert P['entry/d000000001.json']['_work']['title'] == '甲書'


def _load(root):
    import v2common as V
    recs, _, _ = V.load_repo(root)
    return recs, None, None, None


def test_index_matches_entry_extractor_rules(repo, tmp_path):
    shards = BD.build_index(*_idx_args(repo))
    w1 = shards[f'index/works/{BD.shard_of(S.W1):x}.json'][S.W1]
    assert w1 == {'id': S.W1, 'title': '甲書', 'type': 'Work', 'path': os.path.relpath(S.path(repo, 'Work', S.W1), repo),
                  'author': '張三', 'role': '撰'}
    b1 = shards[f'index/books/{BD.shard_of(S.B1):x}.json'][S.B1]
    assert b1['sort_year'] == 1200 and b1['has_image'] is True and b1['work_id'] == S.W1
    e1 = shards[f'index/entities/{BD.shard_of(S.E1):x}.json'][S.E1]
    assert e1['type'] == 'entity' and e1['subtype'] == 'people'
    assert list(shards['index/collections.json']) == [S.C1]
    assert sum(len(v) for v in shards.values()) == 10


def test_write_index_keeps_shard_format(repo):
    shards = BD.build_index(*_idx_args(repo))
    rel = next(k for k in shards if k.startswith('index/works/'))
    p = os.path.join(repo, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(json.dumps({'x': {}}, ensure_ascii=False, indent=1))   # 縮排 1、無尾換行
    assert BD.write_index(repo, shards) == len(shards)
    raw = open(p, encoding='utf-8').read()
    assert raw == json.dumps(shards[rel], ensure_ascii=False, indent=1)
    assert BD.write_index(repo, shards) == 0                                 # 重寫零變動


def _idx_args(root):
    import v2common as V
    recs, _, _ = V.load_repo(root)
    return recs, {}


def test_load_promotions_reads_bim_shape(tmp_path):
    # bim promotion.py 写的是 {production_id, type, promoted_at}；舊式 to／字串也認
    (tmp_path / 'promotions.json').write_text(json.dumps({'version': 1, 'promotions': {
        'd1': {'production_id': 'p1', 'type': 'work', 'promoted_at': '2026-10-07'},
        'd2': {'to': 'p2'}, 'd3': 'p3', 'd4': {'type': 'work'}}}), encoding='utf-8')
    assert BD.load_promotions(str(tmp_path)) == {'d1': 'p1', 'd2': 'p2', 'd3': 'p3'}


def test_load_promotions_reads_shards(tmp_path):
    # 分片形 promotions/<草稿id末2位>.json（promotions-分片方案）；與整檔並存時取並集、分片優先
    d = tmp_path / 'promotions'
    d.mkdir()
    (d / 'xy.json').write_text(json.dumps({'version': 1, 'promotions': {
        'aaxy': {'production_id': 'p1'}, 'bbxy': {'production_id': 'p2'}}}), encoding='utf-8')
    (d / 'z9.json').write_text(json.dumps({'version': 1, 'promotions': {
        'ccz9': {'production_id': 'p3'}}}), encoding='utf-8')
    assert BD.load_promotions(str(tmp_path)) == {'aaxy': 'p1', 'bbxy': 'p2', 'ccz9': 'p3'}
    (tmp_path / 'promotions.json').write_text(json.dumps({'promotions': {
        'aaxy': {'production_id': 'old'}, 'dd00': {'production_id': 'p4'}}}), encoding='utf-8')
    assert BD.load_promotions(str(tmp_path)) == {'aaxy': 'p1', 'bbxy': 'p2', 'ccz9': 'p3', 'dd00': 'p4'}


def test_load_promotions_all_falls_back_to_ref_root(tmp_path):
    # promotions.json 只在正式庫根：草稿庫 build（root 無此檔）要從 ref_root 取；root 有則 root 優先
    draft, prod = tmp_path / 'draft', tmp_path / 'prod'
    draft.mkdir(); prod.mkdir()
    (prod / 'promotions.json').write_text(json.dumps({'promotions': {
        'd1': {'production_id': 'p1'}, 'd2': {'production_id': 'p2'}}}), encoding='utf-8')
    assert BD.load_promotions_all(str(draft), [str(prod)]) == {'d1': 'p1', 'd2': 'p2'}
    (draft / 'promotions.json').write_text(json.dumps({'promotions': {'d2': 'x2'}}), encoding='utf-8')
    assert BD.load_promotions_all(str(draft), [str(prod)]) == {'d1': 'p1', 'd2': 'x2'}
    assert BD.load_promotions_all(str(prod)) == {'d1': 'p1', 'd2': 'p2'}


def test_book_collection_related_both_sides(repo, tmp_path):
    # related_books／related_collections 只存 id 較小一側（SCHEMA〈一〉3）：兩側產物都要有 `_related`
    for typ, rid, extra in (('Book', S.B1, {'related_books': [S.B3]}),
                            ('Collection', S.C1, {'related_books': [S.B2]})):
        d = S.read(repo, typ, rid)
        d.update(extra)
        S.put(repo, typ, d)
    out = str(tmp_path / 'out')
    r, _ = run(repo, out_dir=out)
    assert r['fatal'] == []
    b1, b3, b2, c1 = (entry(out, i) for i in (S.B1, S.B3, S.B2, S.C1))
    assert [(c['id'], c['t'], c['direction']) for c in b1['_related']] == [(S.B3, 'book', 'out')]
    assert [(c['id'], c['t'], c['direction']) for c in b3['_related']] == [(S.B1, 'book', 'in')]
    assert b3['_related'][0]['title'] and b3['_related'][0]['relation'] == 'related'
    assert [(c['id'], c['t'], c['direction']) for c in b2['_related']] == [(S.C1, 'collection', 'in')]
    assert [(c['id'], c['t'], c['direction']) for c in c1['_related']] == [(S.B2, 'book', 'out')]
    assert b1['related_books'] == [S.B3] and 'related_books' not in b3


# ---------- 工作包 C：_has_text／_has_collated 從 book-text 推（--text-index） ----------
def _ver(kind='transcription', quality=None):
    v = {'key': 'default', 'kind': kind, 'label': 'x', 'chapters_total': 1}
    if quality:
        v['quality'] = quality
    return v


def test_text_index_replaces_source_flags(repo):
    S.put(repo, 'Work', {'id': 'w0000000009', 'type': 'work', 'title': '假陽', 'revision': '1.0.0',
                         '_has_text': True, '_has_collated': True})
    r, P = run(repo, check_only=True, text_index={S.W2: [_ver()]})
    assert 'entry/w0000000009.json' in P
    assert '_has_text' not in P['entry/w0000000009.json'] and '_has_collated' not in P['entry/w0000000009.json']
    assert P[f'entry/{S.W2}.json']['_has_text'] is True


def test_text_index_work_inherits_from_book_and_collated(repo):
    r, P = run(repo, check_only=True, text_index={S.B1: [_ver('collated')]})
    assert P[f'entry/{S.B1}.json']['_has_text'] is True and P[f'entry/{S.B1}.json']['_has_collated'] is True
    assert P[f'entry/{S.W1}.json']['_has_text'] is True and P[f'entry/{S.W1}.json']['_has_collated'] is True
    assert '_has_text' not in P[f'entry/{S.B2}.json']


def test_text_index_bad_quality_not_counted(repo):
    ti = {S.W2: [_ver('collated', 'placeholder')], S.W3: [_ver('collated', 'none'), _ver('transcription', 'source')]}
    _, P = run(repo, check_only=True, text_index=ti)
    assert '_has_text' not in P[f'entry/{S.W2}.json'] and '_has_collated' not in P[f'entry/{S.W2}.json']
    assert P[f'entry/{S.W3}.json']['_has_text'] is True and '_has_collated' not in P[f'entry/{S.W3}.json']


def test_text_index_resolves_merged_into_and_reports_dangling(repo):
    S.put(repo, 'Work', {'id': 'w0000000008', 'type': 'work', 'title': '墓碑', 'merged_into': S.W2, 'revision': '1.0.0'})
    r, P = run(repo, check_only=True, text_index={'w0000000008': [_ver()], 'zz9999999999': [_ver()]})
    assert P[f'entry/{S.W2}.json']['_has_text'] is True
    assert '_has_text' not in P['entry/w0000000008.json']
    assert r['dangling_text_ids'] == {'zz9999999999': '記錄不存在'}
    assert r['text_index']['merged_resolved'] == 1


def test_text_index_index_and_entry_same_rule(repo):
    recs, *_ = BD.V.load_repo(repo)
    b = BD.Build(recs, text_index={S.B1: [_ver('collated')]})
    P = b.products()
    sh = BD.build_index(recs, {}, b)
    w1 = sh[f'index/works/{BD.shard_of(S.W1):x}.json'][S.W1]
    assert w1['has_text'] is True and w1['has_collated'] is True      # Work 並其 Book，與 entry 同口徑
    assert P[f'entry/{S.W1}.json']['_has_text'] is True
    b0 = BD.Build(recs)
    assert 'has_text' not in BD.build_index(recs, {}, b0)[f'index/works/{BD.shard_of(S.W1):x}.json'][S.W1]


def test_book_tombstone_excluded_from_work_editions_but_kept_in_index(repo):
    """被并 Book 墓碑（merged_into）不進 Work._books／_edition_count；Book 不再有 _siblings（契約 4）；
    自身 entry 保留 merged_into（308 讀它），index/ 照列（檢索端自行過濾）。"""
    S.put(repo, 'Book', {'id': 'b0000000009', 'type': 'book', 'title': '甲書重複本', 'work_id': S.W1,
                         'merged_into': S.B1, 'revision': '2.0.0'})
    r, P = run(repo, check_only=True)
    w = P[f'entry/{S.W1}.json']
    assert 'b0000000009' not in [c['id'] for c in w['_books']]
    assert w['_edition_count'] == len(w['_books']) == 2
    assert '_siblings' not in P[f'entry/{S.B1}.json']
    stub = P['entry/b0000000009.json']
    assert stub['merged_into'] == S.B1 and '_siblings' not in stub
    assert r['self_check_error_count'] == 0


def test_stream_output_identical_to_dict_build(repo, tmp_path):
    a, b = str(tmp_path / 'a'), str(tmp_path / 'b')
    r1, p1 = run(repo, out_dir=a)
    r2, p2 = run(repo, out_dir=b, stream=True)
    assert p1 is not None and p2 is None
    assert tree_bytes(a) == tree_bytes(b)
    for k in ('entries', 'files_total', 'pages', 'self_check_errors', 'fatal', 'index'):
        assert r1[k] == r2[k], k
    r3, _ = run(repo, out_dir=b, stream=True)
    assert r3['write']['written'] == 0 and r3['write']['removed'] == 0


def test_stream_removes_stale_and_check_only_writes_nothing(repo, tmp_path):
    out = str(tmp_path / 'o')
    run(repo, out_dir=out, stream=True)
    os.remove(S.path(repo, 'Book', S.B3))
    r, _ = run(repo, out_dir=out, stream=True)
    assert not os.path.exists(os.path.join(out, 'entry', f'{S.B3}.json')) and r['write']['removed'] >= 1
    r, _ = run(repo, out_dir=str(tmp_path / 'none'), check_only=True, stream=True)
    assert not os.path.exists(str(tmp_path / 'none')) and 'write' not in r


def test_contained_order_field_and_legacy_details():
    """S5-O：叢編原序只認 contained_in[].order；舊寫法 details「叢編原序 N」已不再讀（2026-11-04 數據遷完）。"""
    assert BD.contained({'id': 'c1', 'order': 15}) == ('c1', {'ord': 15})
    assert BD.contained({'id': 'c1', 'details': '叢編原序 15'}) == ('c1', {})                         # 舊寫法不再讀
    assert BD.contained({'id': 'c1', 'order': 0}) == ('c1', {})                                       # <1 不收
    assert BD.contained({'id': 'c1', 'order': True}) == ('c1', {})                                    # bool 不收
    assert BD.contained({'id': 'c1', 'volume_index': 2}) == ('c1', {'vol': 2})


def test_sym_related_keeps_relation(repo, tmp_path):
    """對象項帶 relation（如「同卷」）時，兩側 `_related` 都帶原詞，不再一律寫 related（A42 2026-11-11）。"""
    d = S.read(repo, 'Book', S.B1)
    d['related_books'] = [{'book_id': S.B3, 'relation': '同卷'}]
    S.put(repo, 'Book', d)
    out = str(tmp_path / 'out')
    r, _ = run(repo, out_dir=out)
    assert r['fatal'] == []
    b1, b3 = entry(out, S.B1), entry(out, S.B3)
    assert [(c['id'], c['relation'], c['direction']) for c in b1['_related']] == [(S.B3, '同卷', 'out')]
    assert [(c['id'], c['relation'], c['direction']) for c in b3['_related']] == [(S.B1, '同卷', 'in')]


def test_book_groups_over_threshold(repo, tmp_path, monkeypatch):
    """版本數超過 BOOK_GROUP：`_books` 照舊全量，另出 `_book_groups` 摘要與 books/<wid>/<g>/<n>.json 分頁。"""
    monkeypatch.setattr(BD, 'BOOK_GROUP', 1)
    out = str(tmp_path / 'out')
    r, _ = run(repo, out_dir=out)
    assert r['fatal'] == []
    w1 = entry(out, S.W1)
    assert len(w1['_books']) == w1['_edition_count'] == 2
    assert [(g['g'], g['n'], g['pages']) for g in w1['_book_groups']] == [(S.C1, 1, 1), ('_none', 1, 1)]
    assert w1['_book_groups'][0]['id'] == S.C1 and 'id' not in w1['_book_groups'][1]
    pg = json.load(open(os.path.join(out, 'books', S.W1, S.C1, '1.json'), encoding='utf-8'))
    assert [c['id'] for c in pg] == [S.B1]
    assert 'books' not in os.listdir(out) or not os.path.exists(os.path.join(out, 'books', S.W2))


def test_sym_related_specific_word_not_downgraded(repo, tmp_path):
    """A 存對象項「同卷」、B 用純 id 指回 A：兩側都保留「同卷」，不被降級為 related。"""
    d = S.read(repo, 'Book', S.B1)
    d['related_books'] = [{'book_id': S.B3, 'relation': '同卷'}]
    S.put(repo, 'Book', d)
    d = S.read(repo, 'Book', S.B3)
    d['related_books'] = [S.B1]
    S.put(repo, 'Book', d)
    out = str(tmp_path / 'out')
    r, _ = run(repo, out_dir=out)
    b1, b3 = entry(out, S.B1), entry(out, S.B3)
    assert [c['relation'] for c in b1['_related']] == ['同卷']
    assert [c['relation'] for c in b3['_related']] == ['同卷']


def test_contents_from_collected_in_sorted_by_volume_and_order(repo):
    """單篇 Work 的 collected_in（可帶 volume_index／order）→ 總集 Work 的 `_contents` 與 contents/ 分頁。"""
    for wid, vol, order in ((S.W2, 160, 5), (S.W3, 159, 2), (S.W4, None, None)):
        d = S.read(repo, 'Work', wid)
        if wid == S.W3:
            d['subtype'] = 'poem'
        item = {'id': S.W5, 'relation': 'collected_in'}
        if vol is not None:
            item.update(volume_index=vol, order=order)
        d.setdefault('related_works', []).append(item)
        S.put(repo, 'Work', d)
    r, P = run(repo, check_only=True)
    assert not r['fatal']
    assert P[f'entry/{S.W5}.json']['_contents'] == {'total': 3, 'pages': 1}
    page = P[f'contents/{S.W5}/1.json']
    assert [(c['id'], c.get('vol'), c.get('ord')) for c in page] == [(S.W3, 159, 2), (S.W2, 160, 5), (S.W4, None, None)]
    # 契約 6：Work 卡片帶 `st`（subtype，book 與缺省不寫）
    assert [c.get('st') for c in page] == ['poem', None, None]


def test_stats_counts_live_records_only(repo, tmp_path):
    """stats.json：存活記錄計數，merged_into 墓碑不計；Work 按 subtype 分（缺省 book）；流式與非流式一致。"""
    r0, P0 = run(repo, check_only=True)
    base = P0['stats.json']
    S.put(repo, 'Book', {'id': 'b0000000009', 'type': 'book', 'title': '甲書重複本', 'work_id': S.W1,
                         'merged_into': S.B1, 'revision': '2.0.0'})
    r, P = run(repo, check_only=True)
    st = P['stats.json']
    assert st == base
    assert set(st) == {'work', 'work_by_subtype', 'modern_study', 'book', 'collection', 'entity', 'facsimile', 'holding'}
    assert st['facsimile'] <= st['book']
    assert st['work'] == sum(st['work_by_subtype'].values())
    live_books = [k for k, v in P.items() if k.startswith('entry/b') and not v.get('merged_into')]
    assert st['book'] == len(live_books)
    a = str(tmp_path / 'a')
    run(repo, out_dir=a, stream=True)
    assert json.load(open(os.path.join(a, 'stats.json'), encoding='utf-8')) == st


def test_stats_exclude_modern_study(repo):
    """現代研究著作（subtype=modern_study）不計入 work／work_by_subtype，單列 modern_study。"""
    _, P0 = run(repo, check_only=True)
    base = P0['stats.json']
    S.put(repo, 'Work', {'id': 'd59m0d3rn001', 'type': 'work', 'title': '某現代研究', 'subtype': 'modern_study',
                         'dynasty': '現代', 'period': 'modern', 'revision': '1.0.0', 'schema_version': 1})
    _, P = run(repo, check_only=True)
    st = P['stats.json']
    assert st['work'] == base['work'] and st['work_by_subtype'] == base['work_by_subtype']
    assert st['modern_study'] == base['modern_study'] + 1
