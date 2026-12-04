#!/usr/bin/env python3
"""宋二轮·作者 批1 落库：python3 apply_b1.py [--apply]。读 plan_b1.json。
新建人物用车道 song-r2-author（mintid）；Work 只加 authors[]、bump revision、记 ai_note；既有 Entity 仅在原无朝代时补 dynasty／period。"""
import json, sys, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import jio, mintid
APPLY = '--apply' in sys.argv
TODAY = '2026-12-04'; LANE = 'song-r2-author'
plan = json.load(open(os.path.join(HERE, 'plan_b1.json')))
def wpath(wid): return glob.glob(os.path.join(jio.ROOT, 'Work', wid[-3], wid[-2], wid[-1], wid + '-*.json'))[0]
def epath(eid): return glob.glob(os.path.join(jio.ROOT, 'Entity', eid[-3], eid[-2], eid[-1], eid + '-*.json'))[0]
new = [p for p in plan if p['new']]
ids = mintid.mint('Entity', LANE, len(new)) if APPLY else ['(待鑄%d)' % i for i in range(len(new))]
newid = {}
# 同名同批并为一人：以 (规范名,方式) 区分，这里批内无重名
for p, i in zip(new, ids): newid[p['wid']] = i
ledger = []
for p in plan:
    wp = wpath(p['wid']); rel = os.path.relpath(wp, jio.ROOT)
    d, fmt = jio.load(rel)
    assert not d.get('merged_into') and not d.get('authors'), p['wid']
    eid = p['eid'] or newid[p['wid']]
    ent_dyn = '宋'
    if p['eid']:
        e, efmt = jio.load(os.path.relpath(epath(p['eid']), jio.ROOT))
        assert not e.get('merged_into')
        ent_dyn = e.get('dynasty') or '宋'
    if p['basis'] == '經義考':
        refs = {'宋志': '《宋史藝文志》', '通考': '《文獻通考經籍考》'}
        if p['ref'] in refs:
            nb = '%s 宋精整二輪·作者：本條原無撰人。《經義考》著錄為「%s」，注「%s%s卷」，與%s本條卷數相合，是同一書；撰人據《經義考》。' % (TODAY, p['ti'].strip('《》') if False else p['orig'], p['ref'], p['n'], refs[p['ref']])
        else:
            nb = '%s 宋精整二輪·作者：本條原無撰人。《經義考》著錄為「%s」，同題；撰人據《經義考》。' % (TODAY, p['orig'])
    else:
        nb = '%s 宋精整二輪·作者：本條原無撰人。《直齋書錄解題》本條載「%s」，撰人據之。' % (TODAY, p['jy'])
    au = {'name': p['name'], 'role': '撰', 'dynasty': ent_dyn, 'entity_id': eid, 'name_basis': nb}
    if p['orig'] != p['name']: au['original_name'] = p['orig']
    d['authors'] = [au]
    jio.addnote(d, '%s 宋精整二輪·作者：補撰人「%s」（%s；%s）。' % (TODAY, p['name'], p['basis'], '新建人物 ' + eid if p['new'] else '挂既有人物 ' + eid))
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
    if APPLY: jio.save(rel, d, fmt)
    ledger.append((p['wid'], p['title'], p['name'], eid, '新建' if p['new'] else '既有'))
    if p['new']:
        note = ('宋精整二輪·作者（%s）新建：《%s》原無撰人，據%s補「%s」；庫中%s。朝代據所著《%s》入宋代書目（%s）定為宋人，生卒、籍貫未考。'
                % (TODAY, p['title'], p['basis'], p['orig'] if p['orig'] == p['name'] else p['orig'] + '（規範為' + p['name'] + '）',
                   '另有同名人物 %s，因時代或事蹟不合（或無佐證），未並' % '、'.join(p['namesakes']) if p['namesakes'] else '查無同名宋人',
                   p['title'], '《經義考》注宋志卷數相合' if p['basis'] == '經義考' else '《直齋書錄解題》'))
        rec = {'schema_version': 1, 'id': eid, 'type': 'entity', 'subtype': 'people', 'primary_name': p['name'],
               'dynasty': '宋', 'dynasty_basis': '據所著《%s》著錄於宋代書目（%s）定宋；%s' % (p['title'], p['basis'], '宋精整二輪·作者 ' + TODAY),
               'period': 'song', 'period_basis': '据 dynasty「宋」归并',
               'ai_note': note, 'revision': '1.0.0', 'revised_at': TODAY}
        if APPLY:
            rel_e = mintid.path_for(eid, p['name'], 'Entity')
            os.makedirs(os.path.dirname(os.path.join(jio.ROOT, rel_e)), exist_ok=True)
            assert not os.path.exists(os.path.join(jio.ROOT, rel_e))
            jio.save(rel_e, rec, (2, '\n'))
    elif p['wid'] in ('d59f2ptrm03l', 'd59f2q87ncox'):   # 原无朝代的既有人物：补 dynasty／period
        rel_e = os.path.relpath(epath(p['eid']), jio.ROOT); e, efmt = jio.load(rel_e)
        if not e.get('dynasty'):
            e['dynasty'] = '宋'; e['dynasty_basis'] = '據所著《%s》著錄於宋代書目（%s）定宋；宋精整二輪·作者 %s' % (p['title'], p['basis'], TODAY)
            e['period'] = 'song'; e['period_basis'] = '据 dynasty「宋」归并'
            jio.addnote(e, '%s 宋精整二輪·作者：原無朝代；《%s》據%s為其撰，定為宋人。' % (TODAY, p['title'], p['basis']))
            rv = (e.get('revision') or '1.0.0').split('.'); e['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); e['revised_at'] = TODAY
            if APPLY: jio.save(rel_e, e, efmt)
print('Work', len(ledger), '新建人物', len(new), '(乾跑)' if not APPLY else '')
if APPLY:
    with open(os.path.join(HERE, '落库台账-b1.tsv'), 'w') as f:
        f.write('work_id\t题名\t撰人\tentity_id\t类型\n' + ''.join('\t'.join(r) + '\n' for r in ledger))
