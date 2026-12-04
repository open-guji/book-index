#!/usr/bin/env python3
"""民国第二轮：全库 authors[].dynasty=「陳」且撰人名以「陳」起者，系姓氏被切作朝代，删该误值；
若 Work.dynasty=「陳」且 authors[0] 为此类，亦删 Work.dynasty 与 dynasty_basis（朝代不明，不硬填）。
真南朝陳人（真諦、江總、月婆首那、慧思、戚袞）不动。名不以「陳」起而朝代为「陳」者列入 r2-陳朝代待核.tsv，不改。
用法：python3 .claude/qa/modern-jingzheng/r2_chen_surname.py dry|apply  （读 /tmp/claude-0/work/chen_files.txt 或自行 git grep）
"""
import sys, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
apply = sys.argv[1] == 'apply'; TODAY = '2026-12-04'; REAL = {'真諦', '江總', '月婆首那', '釋真諦', '釋慧思', '慧思', '戚袞'}
files = subprocess.run(['git', '-c', 'core.quotepath=off', 'grep', '-l', '"dynasty": "陳"', '--', 'Work'], capture_output=True, text=True).stdout.split('\n')
n = 0; tsv = []
for rel in filter(None, files):
    d, fmt = jio.load(rel); ch = []; hold = []
    for a in d.get('authors', []):
        if a.get('dynasty') != '陳' or a.get('name') in REAL: continue
        (ch if str(a.get('name', '')).startswith('陳') else hold).append(a)
    for a in hold: tsv.append('%s\t%s\t%s\t%s' % (d['id'], d['title'], a.get('name'), '朝代為「陳」而名不以陳起，未改'))
    if not ch: continue
    for a in ch: del a['dynasty']
    msg = '撰人「%s」姓氏「陳」被切作 authors[].dynasty，已刪' % '、'.join(a['name'] for a in ch)
    a0 = (d.get('authors') or [{}])[0]
    if d.get('dynasty') == '陳' and a0.get('name') not in REAL and str(a0.get('name', '')).startswith('陳'):
        del d['dynasty']; d.pop('dynasty_basis', None); msg += '；Work.dynasty「陳」由此傳播而來，一併刪（朝代不明，待核）'
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
    jio.addnote(d, '%s 精整·民國R2：%s。' % (TODAY, msg))
    if apply: jio.save(rel, d, fmt)
    n += 1
print('改', n)
if apply: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r2-陳朝代待核.tsv'), 'w', encoding='utf-8').write('id\t題名\t撰人\t說明\n' + '\n'.join(tsv) + '\n')
