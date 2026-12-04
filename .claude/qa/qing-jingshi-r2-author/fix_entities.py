#!/usr/bin/env python3
"""清·经史二轮 B：作者 Entity 订正（证据 entity-fix-evidence.tsv）。
  1. split：同名异人拆分——Ming 人物 Entity（CBDB 生卒在明）被挂到总目著录为清人、版本为清刻／光绪硃卷的 Work 上，
     为每部 Work 新建清代同名人物 Entity（口径同 U5：同名不同书拆单位建），Work 作者位改指新条。
  2. period：Entity 的 dynasty 与 period 自相矛盾处订正（日本等域外朝代 period 留空；清 dynasty 配 qing）。
用法： python3 fix_entities.py [--apply]"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); QA = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, QA)
import jio, mintid
apply = '--apply' in sys.argv
TODAY = '2026-12-04'
def entity(eid):
    g = glob.glob(os.path.join(jio.ROOT, 'Entity/%s/%s/%s/%s-*.json' % (eid[-3], eid[-2], eid[-1], eid)))
    rel = os.path.relpath(g[0], jio.ROOT); d, fmt = jio.load(rel); return rel, d, fmt
def work(wid):
    g = glob.glob(os.path.join(jio.ROOT, 'Work/%s/%s/%s/%s-*.json' % (wid[-3], wid[-2], wid[-1], wid)))
    rel = os.path.relpath(g[0], jio.ROOT); d, fmt = jio.load(rel); return rel, d, fmt
def bump(d):
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
ev = ['kind\tentity_id\tname\twork_id\twork_title\tbefore\tafter\t依据']
# ---- 1. 同名异人拆分 ----
SPLIT = [  # (旧 entity, 姓名, [work ids], 依据)
    ('hixhd2h9bdti', '王恕', ['d59fyt20k64g', 'd59fyepgdedd', 'd59fxt53m8zk', 'd59fxt9f2fi8'],
     '旧条为明王恕（1416–1508，三原，CBDB 62505，著《王端毅公文集》等）；此四部总目均著录「清王恕撰」，版本为清光绪三十年刻本、清宣统三年铅印本、光绪十九／二十一年科举硃卷，与明人不合'),
    ('hixhd2h9bfut', '陳嘉謨', ['d59fxzyftz42'],
     '旧条为明陳嘉謨（1444–1499，巴縣，CBDB 130973）；此部总目著录「清陳嘉謨等纂修」，河北易县陈氏宗谱清抄本，与明人不合'),
]
new = []
for old, nm, wids, why in SPLIT:
    _, oe, _ = entity(old); assert oe['primary_name'] == nm
    for wid in wids:
        rel, wd, fmt = work(wid)
        slot = [i for i, a in enumerate(wd['authors']) if a.get('entity_id') == old]
        assert len(slot) == 1, (wid, slot)
        assert wd['authors'][slot[0]].get('dynasty') == '清'
        new.append((old, nm, wid, rel, wd, fmt, slot[0], why))
ids = mintid.mint('Entity', 'u5作者', len(new)) if apply else ['(待鑄)'] * len(new)
touched = {}
for (old, nm, wid, rel, wd, fmt, slot, why), eid in zip(new, ids):
    note = ('清代經史第二輪作者考證（%s）：同名異人拆分。%s。故為《%s》之清代同名作者另立本條（按 U5 口徑，同名不同書拆單位建；《中國古籍總目》person_uri 一名一號，非同人證據），'
            '舊條 %s 不動。如考得二者實為同一人，可合併。' % (TODAY, why, wd['title'], old))
    rec = {'schema_version': 1, 'id': eid, 'type': 'entity', 'subtype': 'people', 'primary_name': nm, 'dynasty': '清', 'dynasty_basis': '據《中國古籍總目》責任者著錄',
           'ai_note': note, 'revision': '1.0.0', 'revised_at': TODAY}
    ev.append('\t'.join(['split', eid, nm, wid, wd['title'], '作者位指 ' + old + '（明' + nm + '）', '指新條 ' + eid + '（清' + nm + '）', why]))
    if apply:
        erel = mintid.path_for(eid, nm, 'Entity'); os.makedirs(os.path.dirname(os.path.join(jio.ROOT, erel)), exist_ok=True)
        assert not os.path.exists(os.path.join(jio.ROOT, erel)); jio.save(erel, rec, (2, '\n'))
        wd['authors'][slot]['entity_id'] = eid
        jio.addnote(wd, '%s 清代經史第二輪作者考證：作者位「%s」原指明代同名人物 %s，與本書（清代版本）不合，改指新建之清代同名條 %s。' % (TODAY, nm, old, eid)); bump(wd)
        jio.save(rel, wd, fmt)
# ---- 2. dynasty／period 自相矛盾 ----
PER = [  # (entity, new period or None=删除, 依据)
    ('hixi8us1n2vl', None, '岡本監輔：dynasty「日本」，common.md〈域外朝代不入 period 枚举〉，period 留空'),
    ('hixi8us1ybgb', None, '岡千仞：同上'),
    ('hixi8us1ybe5', None, '松井廣吉：同上'),
    ('hixi8us44z8y', None, '渡邊千春：同上'),
    ('hixi8us2ksh8', None, '古城貞吉：同上'),
    ('hixhd2h9bi9o', 'qing', '王琛：dynasty「清」，CBDB 71207 生卒 1681–1762（清），所繫 Work 皆清（含同治元年會試硃卷、[光緒]重纂邵武府志、[江蘇淮陰]清河王氏族譜），period 原作 ming 與 dynasty 相斥'),
    ('hixi8u62nq0h', 'qing', '劉鐸：dynasty「清」，所繫 Work 為光緒十八年會試硃卷、《若水齋古今算學書錄》（2026-10-26 去重 2.1续：清末劉鐸），period 原作 ming 與 dynasty 相斥'),
]
for eid, per, why in PER:
    rel, e, fmt = entity(eid); before = '%s/%s' % (e.get('dynasty'), e.get('period'))
    if per is None: e.pop('period', None); e.pop('period_basis', None)
    else: e['period'] = per; e['period_basis'] = '據 dynasty「清」；2026-12-04 清經史二輪作者考證訂正：' + why
    ev.append('\t'.join(['period', eid, e['primary_name'], '', '', before, '%s/%s' % (e.get('dynasty'), e.get('period')), why]))
    if apply:
        jio.addnote(e, '%s 清代經史第二輪作者考證：dynasty 與 period 自相矛盾，訂正 period（%s）。' % (TODAY, why)); bump(e); jio.save(rel, e, fmt)
open(os.path.join(HERE, 'entity-fix-evidence.tsv'), 'w', encoding='utf-8').write('\n'.join(ev) + '\n')
print('拆分新建 %d、period 订正 %d' % (len(new), len(PER)), '已写' if apply else '（乾跑）')
