#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kanripo KR6 佛藏：库里没有（newwork-guard 判 NEW）的佛典建 Work。
用法（仓根）：python3 -I .claude/qa/kr6-fozang/newworks.py <groups.json> <KR-Catalog 解析.json> [--apply] [--map-out map.json]
groups.json：[[KR号,...],...]，同组（同题同册号只差 a/b/c 后缀）合并成一个 Work。
车道 kr6-fozang（机器号 1911，只铸 Work）。只写 Work，不写 Book／Entity；责任者不挂 Entity，role 据册次推定（未覆核）。
"""
import json, os, re, sys, argparse, datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import mintid

DYN = {'後漢': '東漢', '符秦': '前秦', '姚秦': '後秦', '劉宋': '南朝宋', '元魏': '北魏', '後魏': '北魏', '蕭齊': '南朝齊', '梁': '南朝梁', '陳': '南朝陳', '民國': '民國'}
TODAY = '2026-12-11'
EXT = re.compile(r'^(\d+)卷')


def parse_src(src):
    m = re.search(r'(Taisho Tripitaka|卍 Xuzangjing|Jiaxing Canon|[A-Za-z][A-Za-z ]+?) Vol\. (\w+), No\. (\w+)', src or '')
    return m.groups() if m else (None, None, None)


def role_of(title, src_kind, vol):
    if src_kind == 'Taisho Tripitaka' and vol and vol.isdigit() and int(vol) <= 32 and not re.search(r'(疏|記|鈔|贊|讚|釋|述|義|註|注|科|錄|傳|集|論)$', title):
        return '譯'
    if src_kind == 'Taisho Tripitaka' and vol and vol.isdigit() and 25 <= int(vol) <= 32 and title.endswith('論'):
        return '譯'
    return '撰'


def build(group, cat, wid):
    k0 = group[0]
    c = cat[k0]
    parts = c['title'].split('-')
    title = parts[0].strip()
    dyn = parts[1].strip() if len(parts) > 1 else ''
    au = parts[2].strip() if len(parts) > 2 else ''
    kind, vol, no = parse_src(c.get('source'))
    d = {'schema_version': 1, 'id': wid, 'type': 'work', 'title': title}
    if au and au not in ('失譯', '佚名'):
        a = {'name': au, 'role': role_of(title, kind, vol)}
        if dyn:
            a['dynasty'] = DYN.get(dyn, dyn)
        a['role_basis'] = 'Kanripo 著錄（CBETA 轉寫）所題責任者；責任方式據冊次與題名推定，未覆核'
        d['authors'] = [a]
    elif au in ('失譯', '佚名'):
        d['authors'] = [{'name': '佚名', 'role': '譯' if role_of(title, kind, vol) == '譯' else '撰'}]
    m = EXT.match(c.get('extent') or '')
    if m:
        d['measures'] = [{'unit': '卷', 'number': int(m.group(1))}]
        d['measure_info'] = m.group(1) + '卷'
    srcs = []
    codes = []
    for k in group:
        kd, v, n = parse_src(cat[k].get('source'))
        if kd in ('Taisho Tripitaka', '卍 Xuzangjing') and n:
            mm = re.match(r'0*(\d+)', n)
            cd = ('T' if kd.startswith('Taisho') else 'X') + '%04d' % int(mm.group(1)) + n[mm.end():]
            codes.append(cd)
            srcs.append({'id': 'cbeta-' + cd, 'name': 'CBETA 電子佛典集成', 'type': 'url', 'details': 'https://cbetaonline.dila.edu.tw/zh/' + cd})
    if srcs:
        d['sources'] = srcs
    krs = '、'.join(group)
    ref = ('（%s）' % '、'.join(codes)) if codes else ''
    d['ai_note'] = (TODAY + ' Kanripo KR6 佛藏入庫（車道 kr6-fozang）：據 Kanripo %s%s 新建；%s'
                    '責任者取自 Kanripo／CBETA 著錄「%s」，責任方式為推定、未覆核、未掛 Entity。' % (krs, ref, os.environ.get('KR6_NOTE') or 'newwork-guard 全庫查重未命中。', ('-'.join(parts[1:]) or '無')))
    d['revision'] = '1.0.0'
    d['revised_at'] = TODAY
    d['resources'] = [{'name': 'Kanripo', 'id': 'kanripo', 'url': 'https://www.kanripo.org/text/' + k, 'types': ['text']} for k in group]
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('groups'); ap.add_argument('catalog'); ap.add_argument('--apply', action='store_true'); ap.add_argument('--map-out')
    a = ap.parse_args()
    groups = json.load(open(a.groups)); cat = json.load(open(a.catalog))
    ids = mintid.mint('Work', 'kr6-fozang', len(groups)) if a.apply else ['x' * 12] * len(groups)
    mp = {}
    for g, wid in zip(groups, ids):
        d = build(g, cat, wid)
        fn = '%s-%s.json' % (wid, re.sub(r'[\\/:*?"<>|]', '', d['title']))
        path = os.path.join('Work', wid[-3], wid[-2], wid[-1], fn)
        if a.apply:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            assert not os.path.exists(path)
            open(path, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
        for k in g:
            mp[k] = wid
    print('groups', len(groups), 'applied' if a.apply else 'dry-run')
    if a.map_out:
        json.dump(mp, open(a.map_out, 'w'), ensure_ascii=False)


if __name__ == '__main__':
    main()
