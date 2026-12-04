#!/usr/bin/env python3
"""清·经史二轮 B：CBDB 误链解除（证据 cbdb-unlink-evidence.tsv）。
对象：分母内作者 Entity，有 external_ids.cbdb_id、Entity.dates 只有据版本年推的 floruit（无实录生卒）。
CBDB（2026-12-04 API 全量取回，原始数据 /mnt/project-files/jingzheng/qing-jingshi-r2/cbdb-raw-20261204.jsonl.gz）所载生卒与本条自身著作的最早版本年相斥：
  甲 CBDB 生年晚于最早版本年 5 年以上（作者不能生于自己著作的最早刻本之后）；
  乙 CBDB 卒年早于最早版本年逾 120 年。
处理：删 cbdb_id、external_ids_meta 的 cbdb 项，列 suppressed_fields、ai_note 记一笔；wikidata_id 若有则一并删（多为 CBDB 条的转录）。
用法： python3 unlink_cbdb.py bad.json [--apply]"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import jio
apply = '--apply' in sys.argv
bad = json.load(open(sys.argv[1], encoding='utf-8'))
raw = {}
import gzip
for l in gzip.open('/mnt/project-files/jingzheng/qing-jingshi-r2/cbdb-raw-20261204.jsonl.gz', 'rt', encoding='utf-8'):
    r = json.loads(l); raw[r['id']] = r
ev = ['entity_id\tname\tEntity 最早版本年（floruit）\tCBDB id\tCBDB 姓名\tCBDB 生\tCBDB 卒\tCBDB 朝代\tCBDB 籍貫\t相斥']
n = 0
for b in bad:
    g = glob.glob(os.path.join(jio.ROOT, 'Entity/%s/%s/%s/%s-*.json' % (b['id'][-3], b['id'][-2], b['id'][-1], b['id'])))
    rel = os.path.relpath(g[0], jio.ROOT); e, fmt = jio.load(rel)
    cid = (e.get('external_ids') or {}).get('cbdb_id')
    dt = e.get('dates') or {}
    if not cid or int(cid) != int(next(k for k, v in raw.items() if str(k) == str(cid))) or dt.get('birth') or dt.get('death') or 'CBDB' in (e.get('native_place_basis') or ''): continue
    bi = raw[int(cid)]['basic']
    ev.append('\t'.join(map(str, [e['id'], e['primary_name'], dt.get('floruit'), cid, bi.get('ChName'), bi.get('YearBirth'), bi.get('YearDeath'), bi.get('Dynasty'), bi.get('IndexAddr'), b['why']])))
    n += 1
    if apply:
        ei = e['external_ids']; ei.pop('cbdb_id', None); ei.pop('wikidata_id', None)
        if not ei: e.pop('external_ids')
        m = e.get('external_ids_meta') or {}
        for k in [k for k in m if k.startswith('cbdb')]: m.pop(k)
        if not m: e.pop('external_ids_meta', None)
        e['suppressed_fields'] = sorted(set(e.get('suppressed_fields') or []) | {'cbdb_id'})
        jio.addnote(e, '2026-12-04 清代經史第二輪作者考證：原繫 CBDB %s（%s，%s–%s，%s）與本條自身著作之最早版本年（%s）相斥（%s），判為誤配，解除 cbdb_id（列入 suppressed_fields，補空槽腳本勿再回填）；同時刪由其轉錄之 wikidata_id（如有）。證據見 .claude/qa/qing-jingshi-r2-author/cbdb-unlink-evidence.tsv。' % (cid, bi.get('ChName'), bi.get('YearBirth'), bi.get('YearDeath'), bi.get('IndexAddr'), dt.get('floruit'), b['why']))
        rv = (e.get('revision') or '1.0.0').split('.'); e['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); e['revised_at'] = '2026-12-04'
        jio.save(rel, e, fmt)
open(os.path.join(HERE, 'cbdb-unlink-evidence.tsv'), 'w', encoding='utf-8').write('\n'.join(ev) + '\n')
print(n, '条', '已写' if apply else '（乾跑）')
