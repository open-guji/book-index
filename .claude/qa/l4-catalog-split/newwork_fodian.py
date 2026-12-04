#!/usr/bin/env python3
"""佛典经录 N 档 → 新建 Work（跨经录合并：≥2 部经录著录同题同译者才建）。
译者须在人物库里唯一对上（最长同名子串）；无 loss_status（存佚待核）。用法：newwork_fodian.py [--apply]"""
import os, re, sys, json, pickle, difflib, collections, importlib.util, random
here = os.path.dirname(os.path.abspath(__file__))
def load(name):
    sp_ = importlib.util.spec_from_file_location(name, os.path.join(here, name + ".py")); m = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(m); return m
cs = load("cbeta_split"); sp = cs.sp
sys.path.insert(0, os.path.join(sp.BI, ".claude/qa")); import mintid
ENTS = pickle.load(open(os.environ.get("ENTS", "/tmp/claude-0/sc/ents_all.pkl"), "rb"))
NAMES = sorted((n for n in ENTS if 2 <= len(n) <= 6), key=len, reverse=True)
OKP = {"pre-qin", "qin-han", "three-kingdoms", "jin", "nanbeichao", "sui-tang"}
ORDER = ["2146", "2147", "2148", "2151", "2152", "2145", "2149", "2154", "2034"]
SRCNAME = {"2146": "眾經目錄（法經）", "2147": "眾經目錄（彥琮）", "2148": "眾經目錄（靜泰）"}
SHORT = {"支謙", "法炬", "羅什", "玄奘", "義淨", "法顯", "僧祐", "彥琮", "道宣", "靈裕", "法經", "智昇", "安玄", "支讖", "康僧會", "慧皎", "道安", "慧遠", "曇諦"}
MARK = ["沙門", "三藏法師", "三藏", "法師", "優婆塞", "優婆夷", "律師", "禪師", "世", "年", "時", "比丘", "居士", "大德"]
def person_of(by):
    """byline → (人名, 角色)。只认「[朝代地名＋]称号＋人名＋譯／出／撰」整串，人名须与人物库同名条整串相等。"""
    if re.search(r"[等共與及並。，、]|奉詔|同譯", by): return None
    m = re.match(r"^(.*?)(所譯出|所譯|譯出|譯|出|翻|撰|造|著|述)$", by)
    if not m: return None
    s, tail = m.groups(); role = "撰" if tail in ("撰", "造", "著", "述") else "譯"
    cut = max((s.rfind(k) + len(k) for k in MARK if k in s), default=0)
    p = s[cut:]
    core = p.lstrip("釋")
    if len(core) < 3 and core not in SHORT: return None   # 两字名易撞（「留支」之类），只放行已核的
    return (p, role) if 2 <= len(p) <= 6 else None
def resolve(by):
    r = person_of(by)
    if not r: return None
    p, role = r
    for k in (p, p.lstrip("釋"), "釋" + p.lstrip("釋")):
        c = {x[0]: x for x in ENTS.get(k, []) if x[1] in OKP}
        if len(c) == 1: return list(c.values())[0], role
        if len(c) > 1: return None
    return None
def near_dup(t, names, idx, byname):
    t = sp.norm(t); t = re.sub(r"^(佛說|佛说)", "", t)
    for nm in names:
        for t2 in byname.get(nm, []):
            t2 = re.sub(r"^(佛說|佛说)", "", sp.norm(t2))
            if (min(len(t), len(t2)) >= 4 and (t in t2 or t2 in t)) or difflib.SequenceMatcher(None, t, t2).ratio() >= 0.7: return True
    return False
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
    pool = collections.defaultdict(list)
    for n in ORDER:
        src, sbid = cs.BOOKS[n]
        for e in cs.parse(n):
            if tk.get(cs.tkey(e["title"])) or not e["byline"]: continue
            t = e["title"]
            if not (3 <= len(t) <= 14) or not re.fullmatch(r"[一-鿿]+", t) or re.search(r"[一二三四五六七八九十百]$", t) or re.search(r"[等雜諸]|失譯|別錄|目錄", t[:2]): continue
            r = resolve(e["byline"])
            if not r: continue
            pool[(cs.tkey(t), r[0][0], r[1])].append((n, e, r[0]))
    new = []; skipped = collections.Counter()
    for (tk_, eid, role), L in pool.items():
        if len({n for n, _, _ in L}) < 2: skipped["单源"] += 1; continue
        ent = L[0][2]; names = {ent[3], ent[3].lstrip("釋")}
        title = collections.Counter(e["title"] for _, e, _ in L).most_common(1)[0][0]
        if near_dup(title, names, idx, byname): skipped["同译者近题"] += 1; continue
        new.append((title, ent, role, L))
    print("池", len(pool), "可建", len(new), dict(skipped))
    if not apply:
        random.seed(5)
        for t, ent, role, L in random.sample(new, min(60, len(new))): print(t, "|", ent[3], ent[2], role, "|", [n for n, _, _ in L], "|", L[0][1]["byline"][:18], L[0][1]["juan"])
        return
    ids = mintid.mint("Work", "l4", len(new)); today = __import__("datetime").date.today().isoformat()
    PERD = {"nanbeichao": None}
    for (title, ent, role, L), i in zip(new, ids):
        a = {"name": ent[3], "role": role, "entity_id": ent[0]}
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
        d["ai_note"] = (today + " L4 目錄書拆分：據 CBETA 經錄（%s）同題同譯者≥2 部著錄新建（庫內無同題 Work）。譯者名與人物庫唯一同名條對上，未逐條覆核；存佚未判，待佛典存佚核（可對 CBETA 大正藏經題）。" % "、".join(sorted({cs.BOOKS[n][0] for n, _, _ in L})))
        d["revision"] = "1.0.0"; d["revised_at"] = today
        p = "Work/%s/%s/%s/%s-%s.json" % (i[-3], i[-2], i[-1], i, title)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print("新建 Work", len(new))
if __name__ == "__main__": main()
