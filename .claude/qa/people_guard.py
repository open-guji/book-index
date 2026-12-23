#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人物新建／修改守門（A12，2026-12-23）：check_v2 --people-guard 調用，也可單獨跑。

規則（全庫干跑 2026-12-23 於 main 1f4b3a77：扫 Entity 179,426 檔、解析失敗 0、有效人物 126,629）：
  G01 ERROR  兩條非墓碑人物共享 wikidata_id／viaf_id／cbdb_id（干跑命中 0）。
             已知 Wikidata 側本身錯者，在 check_v2_allow.txt 加 `<id> G01 <理由>` 降為 INFO。
  G02 WARN   同名＋同 dynasty＋同生年＋同卒年的兩條非墓碑人物（干跑命中 0）。
  G03 WARN   dynasty 與 period 相差兩格以上（相鄰一格＝易代之人，不報；干跑命中見 PR）。
  G04 WARN   native_place_entity_id 指向跨朝概念條，而該概念下已有朝代條可選（干跑命中 1,077；
             多半是同概念下各朝都有、人物朝代難唯一對上，故只 WARN，不改數據）。
用法：python3 people_guard.py [--root DIR] [--paths P…]（無 --paths＝全庫）
輸出：先印掃描檔數與有效人物數（防「扫 0 文件全过」），再印各碼計數；有 ERROR 則退出碼 1。
"""
import argparse, collections, json, os, sys

DP = {'清': 'qing', '明': 'ming', '元': 'liao-jin-yuan', '遼': 'liao-jin-yuan', '金': 'liao-jin-yuan',
      '唐': 'sui-tang', '隋': 'sui-tang', '五代': 'five-dynasties', '宋': 'song', '北宋': 'song',
      '南宋': 'song', '趙宋': 'song', '漢': 'qin-han', '秦': 'qin-han', '西漢': 'qin-han', '東漢': 'qin-han',
      '晉': 'jin', '西晉': 'jin', '東晉': 'jin', '中華民國': 'modern', '現代': 'modern'}
ORDER = ['pre-qin', 'qin-han', 'three-kingdoms', 'jin', 'nanbeichao', 'sui-tang', 'five-dynasties', 'song',
         'liao-jin-yuan', 'ming', 'qing', 'modern']   # period 序；相鄰一格視為易代之人（秦末、明清之際、清末民初），不報
ID_KEYS = ('wikidata_id', 'viaf_id', 'cbdb_id')
ERROR, WARN, INFO = "ERROR", "WARN", "INFO"


def _entities(root):
    base = os.path.join(root, 'Entity')
    for dp, _dn, fn in os.walk(base):
        for f in sorted(fn):
            if f.endswith('.json'):
                p = os.path.join(dp, f)
                yield os.path.relpath(p, root).replace(os.sep, '/'), p


def build_index(root):
    """回 (index, n_files, n_bad)。index 含：ids、names、places（place id→(level, concept_id)）、concept_children。"""
    ids = collections.defaultdict(list)
    names = collections.defaultdict(list)
    places, children = {}, collections.defaultdict(list)
    n = bad = 0
    for rel, p in _entities(root):
        n += 1
        try:
            d = json.load(open(p, encoding='utf-8'))
        except (ValueError, UnicodeDecodeError):
            bad += 1
            continue
        if not isinstance(d, dict) or d.get('merged_into'):
            continue
        st = d.get('subtype')
        if st == 'place':
            places[d.get('id')] = d.get('place_level') or 'concept'
            if d.get('place_level') == 'concrete' and d.get('concept_id'):
                children[d['concept_id']].append(d['id'])
        elif st == 'people':
            ex = d.get('external_ids') or {}
            for k in ID_KEYS:
                v = ex.get(k)
                if v not in (None, ''):
                    ids[(k, str(v))].append(d['id'])
            dt = d.get('dates') or {}
            if isinstance(dt, dict) and dt.get('birth') and dt.get('death'):
                names[(d.get('primary_name'), d.get('dynasty'), dt['birth'], dt['death'])].append(d['id'])
    return {'ids': ids, 'names': names, 'places': places, 'children': children}, n, bad


def check_rec(rec, idx):
    """單條人物檢查，回 [(code, level, field, detail)]。"""
    out = []
    if rec.get('subtype') != 'people' or rec.get('merged_into'):
        return out
    me = rec.get('id')
    ex = rec.get('external_ids') or {}
    for k in ID_KEYS:
        v = ex.get(k)
        if v in (None, ''):
            continue
        others = [i for i in idx['ids'].get((k, str(v)), []) if i != me]
        if others:
            out.append(("G01", ERROR, "external_ids." + k, "與 %s 共享 %s=%s" % (",".join(others[:3]), k, v)))
    dt = rec.get('dates') or {}
    if isinstance(dt, dict) and dt.get('birth') and dt.get('death'):
        others = [i for i in idx['names'].get((rec.get('primary_name'), rec.get('dynasty'), dt['birth'], dt['death']), []) if i != me]
        if others:
            out.append(("G02", WARN, "primary_name", "同名同朝同生卒：%s" % ",".join(others[:3])))
    dy, pe = rec.get('dynasty'), rec.get('period')
    if dy in DP and pe in ORDER and abs(ORDER.index(pe) - ORDER.index(DP[dy])) >= 2:
        out.append(("G03", WARN, "period", "dynasty=%s 與 period=%s 不對應" % (dy, pe)))
    pid = rec.get('native_place_entity_id')
    if pid and idx['places'].get(pid) == 'concept' and idx['children'].get(pid) and rec.get('dynasty'):
        out.append(("G04", WARN, "native_place_entity_id", "指向跨朝概念條，其下有 %d 個朝代條可選" % len(idx['children'][pid])))
    return out


def load_allow(path):
    out = set()
    if os.path.exists(path):
        for ln in open(path, encoding='utf-8'):
            f = ln.split()
            if len(f) >= 2 and not ln.startswith('#'):
                out.add((f[0], f[1]))
    return out


def run(root, paths=None, idx=None):
    """回 (rows, n_scanned, n_people_checked, n_bad)；rows＝[(relpath, id, code, level, field, detail)]。"""
    allow = load_allow(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_v2_allow.txt'))
    n_bad = 0
    if idx is None:
        idx, n_total, n_bad = build_index(root)
    targets = [(r, os.path.join(root, r)) for r in paths if r.startswith('Entity/')] if paths else list(_entities(root))
    rows, npeople = [], 0
    for rel, p in targets:
        if not os.path.isfile(p):
            continue
        try:
            d = json.load(open(p, encoding='utf-8'))
        except (ValueError, UnicodeDecodeError):
            continue
        if isinstance(d, dict) and d.get('subtype') == 'people' and not d.get('merged_into'):
            npeople += 1
        for c, lv, f, det in check_rec(d, idx) if isinstance(d, dict) else []:
            if (d.get('id'), c) in allow:
                lv = INFO
            rows.append((rel, d.get('id'), c, lv, f, det))
    return rows, len(targets), npeople, n_bad


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    ap.add_argument('--paths', nargs='+')
    ap.add_argument('--csv')
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    rows, nfiles, npeople, nbad = run(root, [x.replace('\\', '/') for x in a.paths] if a.paths else None)
    print('# people_guard：查 %d 檔（其中有效人物 %d），解析失敗 %d' % (nfiles, npeople, nbad), file=sys.stderr)
    cnt = collections.Counter((r[2], r[3]) for r in rows)
    for (c, lv), v in sorted(cnt.items()):
        print('%s\t%s\t%d' % (c, lv, v), file=sys.stderr)
    if a.csv:
        import csv
        with open(a.csv, 'w', encoding='utf-8', newline='') as fh:
            w = csv.writer(fh); w.writerow(['path', 'id', 'code', 'level', 'field', 'detail']); w.writerows(rows)
    return 1 if any(r[3] == ERROR for r in rows) else 0


if __name__ == '__main__':
    sys.exit(main())
