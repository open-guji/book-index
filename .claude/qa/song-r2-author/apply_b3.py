#!/usr/bin/env python3
"""宋二轮·作者 批3 落库：python3 apply_b3.py [--apply]。读 plan_b3.json。
规则同批1第2条：《直齋書錄解題》本条明载「某某撰」。撰人取同名且朝代相容之唯一既有 Entity；查无同名宋人才新建（车道 song-r2-author，仅 Entity）。
Work 只加 authors[]、bump revision、记 ai_note；period 不动。"""
import json, sys, glob, os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import jio, mintid
APPLY = '--apply' in sys.argv
TODAY = '2026-12-06'; LANE = 'song-r2-author'
plan = json.load(open(os.path.join(HERE, 'plan_b3.json')))
def wpath(wid): return glob.glob(os.path.join(jio.ROOT, 'Work', wid[-3], wid[-2], wid[-1], wid + '-*.json'))[0]
def epath(eid): return glob.glob(os.path.join(jio.ROOT, 'Entity', eid[-3], eid[-2], eid[-1], eid + '-*.json'))[0]
new = [p for p in plan if p[3] is None]
ids = mintid.mint('Entity', LANE, len(new)) if APPLY else ['(待鑄%d)' % i for i in range(len(new))]
newid = {p[0]: i for p, i in zip(new, ids)}
ledger = []
for wid, title, name, eid, quote in plan:
    wp = wpath(wid); rel = os.path.relpath(wp, jio.ROOT)
    d, fmt = jio.load(rel)
    assert not d.get('merged_into') and not d.get('authors') and d['period'] == 'song', wid
    isnew = eid is None
    eid = eid or newid[wid]
    dyn = '宋'
    if not isnew:
        e, efmt = jio.load(os.path.relpath(epath(eid), jio.ROOT)); assert not e.get('merged_into')
        dyn = e.get('dynasty') or '宋'
    nb = '%s 宋精整二輪·作者：本條原無撰人。《直齋書錄解題》本條載「%s」，撰人據之。' % (TODAY, quote)
    d['authors'] = [{'name': name, 'role': '撰', 'dynasty': dyn, 'entity_id': eid, 'name_basis': nb}]
    jio.addnote(d, '%s 宋精整二輪·作者：補撰人「%s」（直齋明載；%s）。' % (TODAY, name, '新建人物 ' + eid if isnew else '挂既有人物 ' + eid))
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
    if APPLY: jio.save(rel, d, fmt)
    ledger.append((wid, title, name, eid, '新建' if isnew else '既有', quote))
    if isnew:
        note = ('宋精整二輪·作者（%s）新建：《%s》原無撰人，據《直齋書錄解題》本條「%s」補「%s」；查無同名宋人。朝代據所著《%s》入宋代書目定為宋人，生卒、籍貫未考。'
                % (TODAY, title, quote, name, title))
        rec = {'schema_version': 1, 'id': eid, 'type': 'entity', 'subtype': 'people', 'primary_name': name,
               'dynasty': '宋', 'dynasty_basis': '據所著《%s》著錄於《直齋書錄解題》（宋代書目）定宋；宋精整二輪·作者 %s' % (title, TODAY),
               'period': 'song', 'period_basis': '据 dynasty「宋」归并',
               'ai_note': note, 'revision': '1.0.0', 'revised_at': TODAY}
        if APPLY:
            rel_e = mintid.path_for(eid, name, 'Entity')
            os.makedirs(os.path.dirname(os.path.join(jio.ROOT, rel_e)), exist_ok=True)
            assert not os.path.exists(os.path.join(jio.ROOT, rel_e))
            jio.save(rel_e, rec, (2, '\n'))
print('Work', len(ledger), '新建人物', len(new), '(乾跑)' if not APPLY else '')
if APPLY:
    with open(os.path.join(HERE, '落库台账-b3.tsv'), 'w') as f:
        f.write('work_id\t题名\t撰人\tentity_id\t类型\t直齋原句\n' + ''.join('\t'.join(r) + '\n' for r in ledger))
