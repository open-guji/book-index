#!/usr/bin/env python3
"""C-3 续：把 C-3 新建的机构条中确系同一机构的异名并条（keeper 取作者位多者；被并名记 keeper 别名「別稱」，被并条写墓碑）。
    python3 merge_org.py [--apply]     台账写到 机构并条/merges.json"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); QA = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(QA, 'entity-governance-1025'), os.path.join(QA, 'dedup-confirmed-163'), QA]
import egov, entity_merge, apply_batch, jio  # noqa: E402
apply = '--apply' in sys.argv
apply_batch.BY = '清經史二輪作者線-機構并條'
C = {x['name']: x for x in json.load(open(os.path.join(HERE, '机构/台账/created.json'), encoding='utf-8'))}
G = [('總理各國事務衙門', ['總理衙門', '總理各國通商事務衙門'], '總理衙門（總署）即總理各國事務衙門，咸豐十一年設，「通商」為初名全稱'),
     ('宗人府玉牒館', ['玉牒館'], '玉牒館即宗人府所屬纂修玉牒之館，作者位所繫書皆為玉牒'),
     ('廣智書局編輯部', ['廣智編輯部'], '廣智編輯部為廣智書局編輯部之省稱'),
     ('浙江清理財政局', ['浙江清理財政總局'], '同為浙江清理財政局（宣統間設），「總局」為著錄異稱'),
     ('直隸天津工藝總局', ['直隸工藝總局'], '直隸工藝總局設於天津，著錄或冠「天津」'),
     ('安徽清理財政局', ['安徽財政清理局'], '清理財政局與財政清理局為同一機構（光緒末宣統初各省財政清理機構）之異稱'),
     ('山西清理財政局', ['山西財政清理局'], '同上，山西清理財政局之異稱'),
     ('浙江通省鹽茶牙釐總局', ['浙江鹽茶牙釐總局'], '「通省」為著錄加字，同為浙江鹽茶牙釐總局'),
     ('修訂法律館', ['法律館'], '法律館為修訂法律館之省稱（沈家本主持）')]
refmap = egov.build_ref_map(egov.scan_authored()); egov.patch_entity_merge(refmap)
ledger = []
for kn, ls, why in G:
    k = C[kn]['entity_id']
    for ln in ls:
        l = C[ln]['entity_id']
        print('并', ln, l, '->', kn, k, '作者位', len(C[ln]['slots']))
        if not apply: continue
        s = entity_merge.merge(l, k, reason=why, rule='C-3 機構異名并條（同一機構，名稱著錄不同）', date='2026-12-04', by=apply_batch.BY)
        rel = apply_batch.path_of('people', k); d, fmt = jio.load(rel)
        if ln not in {x.get('name') for x in d.get('alt_names') or []}:
            d.setdefault('alt_names', []).append({'name': ln, 'type': '別稱', 'note': '并入重出機構條（%s）：%s' % (l, why)})
            jio.save(rel, d, fmt)
        ledger.append({'keeper': k, 'loser': l, 'keeper_name': kn, 'loser_name': ln, 'why': why, 'summary': s})
if apply:
    os.makedirs(os.path.join(HERE, '机构并条'), exist_ok=True)
    json.dump(ledger, open(os.path.join(HERE, '机构并条/merges.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, '机构并条/merge-evidence.tsv'), 'w', encoding='utf-8') as f:
        f.write('keeper\tkeeper名\tloser\tloser名\t理由\n' + ''.join('%s\t%s\t%s\t%s\t%s\n' % (x['keeper'], x['keeper_name'], x['loser'], x['loser_name'], x['why']) for x in ledger))
print('并 %d 条' % sum(len(g[1]) for g in G))
