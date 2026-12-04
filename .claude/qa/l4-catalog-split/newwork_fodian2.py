#!/usr/bin/env python3
"""佛典经录单源 N 组 → 对照 CBETA 大正藏判存佚后新建 Work（用户 2026-12-04 定）。
只处理译（role=譯）：题名＋译者对上大正藏 → extant；题名不在大正藏 → lost；题名在而译者对不上 → 跳过。
用法：newwork_fodian2.py [--apply]；环境：CB（T55 目录）、CT（cbeta_t.pkl）、ENTS（ents_all.pkl）"""
import os, re, sys, json, pickle, collections, random, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
def load(name):
    s_ = importlib.util.spec_from_file_location(name, os.path.join(here, name + ".py")); m = importlib.util.module_from_spec(s_); s_.loader.exec_module(m); return m
nf = load("newwork_fodian"); cs = nf.cs; sp = nf.sp; mintid = nf.mintid
CT = pickle.load(open(os.environ.get("CT", "/tmp/claude-0/sc/cbeta_t.pkl"), "rb"))
import difflib
VAR = str.maketrans("誡鋡盤瑠琉涅槃彌勒呪咒曇𦘕婬淫", "戒含槃琉琉涅槃彌勒咒咒曇經淫淫")
def fold2(s): return cs.tkey(s).translate(VAR)
def fold(s): return cs.tkey(s)
CBT = collections.defaultdict(list)
for no, v in CT.items():
    for t in v["titles"]: CBT[fold(t)].append((no, v["byline"]))
NAMES_OF = collections.defaultdict(set)
for k, L in nf.ENTS.items():
    for x in L: NAMES_OF[x[0]].add(k)
_orig_norm = sp.norm
sp.norm = lambda t: _orig_norm(t).translate(VAR)   # 近题查重也折叠异写（阿鋡/阿含、誡/戒 等）
def main():
    apply = "--apply" in sys.argv
    sp.SC = os.environ.get("SC", "/tmp/claude-0/sc/")
    idx, by = sp.load_idx()
    tk = collections.defaultdict(list); byname = collections.defaultdict(list)
    for w, v in idx.items():
        for t in [v["t"]] + list(v["at"] or []):
            if isinstance(t, str) and t: tk[cs.tkey(t)].append(w)
        for a in v["a"]:
            for k in {a, a.lstrip("釋")}: byname[k].append(v["t"])
    pool = collections.defaultdict(list); SECS = collections.defaultdict(set)
    for n in nf.ORDER:
        for e in cs.parse(n): SECS[cs.tkey(e["title"])].add((n, e["sec"]))
    for n in nf.ORDER:
        for e in cs.parse(n):
            if tk.get(cs.tkey(e["title"])) or not e["byline"]: continue
            t = e["title"]
            if not (3 <= len(t) <= 14) or not re.fullmatch(r"[一-鿿]+", t) or re.search(r"[一二三四五六七八九十百]$", t) or re.search(r"[等雜諸]|失譯|別錄|目錄", t[:2]): continue
            r = nf.resolve(e["byline"])
            if not r or r[1] != "譯": continue
            pool[(cs.tkey(t), r[0][0])].append((n, e, r[0]))
    new = []; sk = collections.Counter()
    for (tk_, eid, ), L in pool.items():
        if len({n for n, _, _ in L}) >= 2: sk["多源(已走上一批)"] += 1; continue
        ent = L[0][2]; names = {ent[3], ent[3].lstrip("釋")}
        title = collections.Counter(e["title"] for _, e, _ in L).most_common(1)[0][0]
        if nf.near_dup(title, names, idx, byname): sk["同译者近题"] += 1; continue
        hits = CBT.get(tk_, [])
        if hits:
            core = {x.lstrip("釋") for x in NAMES_OF[eid] if len(x.lstrip("釋")) >= 2}
            ok = [h for h in hits if any(c in h[1] for c in core)]
            if not ok: sk["大正藏有同题但译者不符"] += 1; continue
            new.append((title, ent, L, "extant", ok[0][0])); continue
        # 题名别写：去「經」或加「經」后再查
        core = {x.lstrip("釋") for x in NAMES_OF[eid] if len(x.lstrip("釋")) >= 2}
        near = False
        for k2, hs in CBT.items():
            if not any(any(c in h[1] for c in core) for h in hs): continue
            a_, b_ = fold2(tk_), fold2(k2)
            if (min(len(a_), len(b_)) >= 4 and (a_ in b_ or b_ in a_)) or difflib.SequenceMatcher(None, a_, b_).ratio() >= 0.6: near = True; break
        if near: sk["大正藏同译者有近题"] += 1; continue
        secs = SECS.get(tk_, set())
        if not any(re.search(r"有譯無本|闕本|失本|無本", sc) for _, sc in secs): sk["经录未标闕本"] += 1; continue
        new.append((title, ent, L, "lost", None))
    merged = []; seen = {}
    for x in new:
        key = None
        for (eid2, t2), j in seen.items():
            r_ = difflib.SequenceMatcher(None, fold2(x[0]), fold2(t2)).ratio()
            if (eid2 == x[1][0] and r_ >= 0.8) or r_ >= 0.95: key = j; break
        if key is None:
            seen[(x[1][0], x[0])] = len(merged); merged.append(list(x))
        else:
            merged[key][2] = merged[key][2] + x[2]; sk["新建内部合并"] += 1
    new = [tuple(m) for m in merged]
    c = collections.Counter(x[3] for x in new)
    print("池", len(pool), "可建", len(new), dict(c), dict(sk))
    if not apply:
        random.seed(3)
        for t, ent, L, st, no in random.sample(new, min(50, len(new))): print(st, no, t, "|", ent[3], "|", L[0][1]["byline"][:16], [x[0] for x in L])
        return
    ids = mintid.mint("Work", "l4", len(new)); today = __import__("datetime").date.today().isoformat()
    for (title, ent, L, st, no), i in zip(new, ids):
        a = {"name": ent[3], "role": "譯", "entity_id": ent[0]}
        if ent[2]: a["dynasty"] = ent[2]
        d = {"schema_version": 1, "id": i, "type": "work", "title": title, "authors": [a]}
        juans = {e["juan"] for _, e, _ in L if e["juan"]}
        if len(juans) == 1:
            ju = juans.pop()
            if re.fullmatch(r"[一二三四五六七八九十百千]+卷", ju): d["measures"] = [{"unit": "卷", "number": cs.cn2n(ju[:-1])}]; d["measure_info"] = ju
        ib = []
        for n, e, _ in L:
            src, sbid = cs.BOOKS[n]
            x = {"source": src, "source_bid": sbid, "title_info": e["title"] + e["juan"], "author_info": e["byline"], "section": e["sec"], "juan_count": e["juan"]}
            if e["text"]: x["summary"] = e["text"]
            ib.append({k: v for k, v in x.items() if v})
        d["indexed_by"] = ib
        if ent[1]: d["period_upper"] = ent[1] if ent[1] != "pre-qin" else "qin-han"; d["period_upper_basis"] = "據責任者《%s》所屬時代，且所繫經錄均不晚於唐" % ent[3]
        srcs = "、".join(sorted({cs.BOOKS[n][0] for n, _, _ in L}))
        if st == "extant":
            d["loss_status"] = "extant"
            d["loss_status_evidence"] = {"basis": today + " 推斷，未逐條覆核：大正藏（CBETA）T%s 有同題經，譯者與《%s》著錄一致。" % (no, srcs)}
        else:
            d["loss_status"] = "lost"
            d["loss_status_evidence"] = {"basis": today + " 推斷，未逐條覆核：經錄自注「有譯無本／闕本」（《%s》），大正藏（CBETA）無同題及同譯者近題經，庫中無同題 Work。依「幾乎沒有直接引用即全佚」判為 lost；後見傳本或引用，改 partially_extant／extant。" % srcs}
        d["ai_note"] = today + " L4 目錄書拆分：據佛典經錄（%s）單部著錄新建（庫內無同題 Work），譯者名與人物庫唯一同名條對上；存佚依大正藏對照判定，未逐條覆核。" % srcs
        d["revision"] = "1.0.0"; d["revised_at"] = today
        p = "Work/%s/%s/%s/%s-%s.json" % (i[-3], i[-2], i[-1], i, title)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print("新建 Work", len(new))
if __name__ == "__main__": main()
