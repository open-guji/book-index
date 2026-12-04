#!/usr/bin/env python3
"""民国第二轮·作者 Entity 补充：按 r2-entity-wikidata计划.tsv 补 dates（只补缺，不覆盖）、wikidata_id、cbdb_id。
来源 Wikidata（原始响应存项目文件夹 jingzheng/minguo-r2/raw、raw-cand）。取用条件：唯一人物候选；名字与 Entity 主名一致；生卒年合理；
与其名下 Work 的版本年相合（最早版本年距生年 12–90 年，卒后 40 年内）；名下 Work 无清以前者；与库内已有生卒、cbdb_id 冲突者不写。
用法（book-index 根目录）：python3 .claude/qa/modern-jingzheng/r2_entity_wikidata.py dry|apply
"""
import sys, os, csv, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
HERE = os.path.dirname(os.path.abspath(__file__)); apply = sys.argv[1] == 'apply'; TODAY = '2026-12-04'
n = 0
for r in list(csv.DictReader(open(os.path.join(HERE, 'r2-entity-wikidata计划.tsv'), encoding='utf-8'), delimiter='\t')):
    p = glob.glob(f'Entity/*/*/*/{r["eid"]}-*.json')[0]; d, fmt = jio.load(p)
    dt = d.setdefault('dates', {}) if (r['birth'] or r['death']) else d.get('dates') or {}
    note = []
    if r['birth'] and not dt.get('birth'): dt['birth'] = int(r['birth']); note.append('birth=' + r['birth'])
    if r['death'] and not dt.get('death'): dt['death'] = int(r['death']); note.append('death=' + r['death'])
    if note:
        dt['basis'] = 'Wikidata %s（精整·民國R2，唯一同名＋名下版本年相合）' % r['qid'] if not dt.get('basis') else dt['basis']
        if 'basis' in dt and 'Wikidata' not in dt['basis'] and note: dt['basis'] = dt['basis'] + '；補 ' + '、'.join(x.split('=')[0] for x in note) + ' 據 Wikidata ' + r['qid']
    ex = d.setdefault('external_ids', {}) if (r['wikidata_id'] or r['cbdb_id']) else d.get('external_ids') or {}
    if r['wikidata_id'] and not ex.get('wikidata_id'): ex['wikidata_id'] = r['wikidata_id']; note.append('wikidata_id')
    if r['cbdb_id'] and not ex.get('cbdb_id'):
        ex['cbdb_id'] = int(r['cbdb_id']); note.append('cbdb_id')
        m = d.setdefault('external_ids_meta', {})
        m.setdefault('cbdb_match', 'manual'); m.setdefault('cbdb_source', 'Wikidata %s P497；唯一同名＋名下版本年相合（精整·民國R2 %s）' % (r['qid'], TODAY))
    if not note: continue
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
    jio.addnote(d, '%s 精整·民國R2：據 Wikidata %s 補 %s。' % (TODAY, r['qid'], '、'.join(note)))
    if apply: jio.save(p, d, fmt)
    n += 1
print('改', n)
