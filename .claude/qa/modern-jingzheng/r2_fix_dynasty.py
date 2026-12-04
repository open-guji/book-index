#!/usr/bin/env python3
"""民国第二轮：Work.dynasty 误值清理。
 1) 8 条 [民国]方志稿：authors[].dynasty 写成「陳」（姓氏被切作朝代前缀），传播成 Work.dynasty「陳」。改 Work.dynasty=民國，basis 据题名冠「民國」；删 authors[].dynasty 的误值「陳」。
 2) 4 条 Work.dynasty「近代」（common.md 将「近代」归入中華人民共和國，与版本年相悖）：改民國，basis edition_evidence。
用法（book-index 根目录）：python3 .claude/qa/modern-jingzheng/r2_fix_dynasty.py dry|apply
"""
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
apply = sys.argv[1] == 'apply'; TODAY = '2026-12-04'
CH = {'d59fyq5q1udd': '陳祖蔭', 'd59fyphos0lc': '陳鐵梅', 'd59fyplfxrsx': '陳宗棠', 'd59fyq91ahvk': '陳時江', 'd59fypl0bwn4': '陳政均', 'd59fyq8hbb41': '陳應康', 'd59fypgyvbi8': '陳鍾華', 'd59fypj0835t': '陳元慎'}
JD = {'d59fxu0feku9': '民國二十五年日本東京鉛印學庸新義本', 'd59fypwnjk74': '民國二十二年稿本', 'd59fyrkjjo5c': '民國二十七年燕京大學圖書館鉛印本', 'd59fxr8cllvl': '民國三十年開明書店影印本'}
def path(i): return glob.glob(f'Work/{i[-3]}/{i[-2]}/{i[-1]}/{i}-*.json')[0]
def bump(d):
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
n = 0
for i in list(CH) + list(JD):
    rel = path(i); d, fmt = jio.load(rel)
    old = d.get('dynasty')
    if i in CH:
        assert old == '陳', (i, old)
        d['dynasty_basis'] = '題名冠「民國」（姓氏「陳」誤作朝代前綴，已去）'
        for a in d.get('authors', []):
            if a.get('dynasty') == '陳' and str(a.get('name', '')).startswith('陳'): del a['dynasty']
        why = '姓氏「陳」被切作 authors[].dynasty，傳播成 Work.dynasty「陳」，改民國，並刪 authors[].dynasty 之誤值'
    else:
        assert old == '近代', (i, old)
        d['dynasty_basis'] = 'edition_evidence: 版本「%s」' % JD[i]
        why = 'Work.dynasty「近代」依 common.md 屬中華人民共和國，與版本年（民國）相悖，改民國'
    d['dynasty'] = '民國'
    bump(d); jio.addnote(d, '%s 精整·民國R2：%s。原值：dynasty=%s。' % (TODAY, why, old))
    if apply: jio.save(rel, d, fmt)
    n += 1
print(n)
