#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""鑄 id 與辨 id 之型。

**所以立此**：兩事久卡諸道——
1. 立新 work（nanbeichao G 類「串條待拆」5 條、undated「倪思八題」6 條）皆須新 id，
   而真正之生成器在庫外（`book-index-manager`，使用者機上 D:/workspace），車道取不到。
2. 坑 61：本座曾把 `related_works` 裡的 id 一概當作 Work，險刪 84 條有效之
   Collection 引用（8rlcsybg2hhm 十三經、8rlcsybg2hhi 二十四史……）。
   **而 id 自己就寫著它是什麼型**——bit 61-59 即 type。一行可辨，卻靠肉眼猜。

規範見 overview/设计文档/古籍索引/索引ID.md（v2.0，2026-05-14），本檔只是其 64 位
布局之忠實實作，非另立一套：

    bit 63 Sign(固定0) │ bit 62 Status(0=Official,1=Draft) │ bit 61-59 Type
    bit 58-19 Timestamp(40 位；Official 用秒，Draft 用毫秒) │ bit 18-8 MachineID │ bit 7-0 Sequence

已以庫中現有之 id 反驗：d59f2pwcbh1d→type=3(Work) ts=2026-08-25T15:21:23、
hixhd2h9be75→type=4(Entity)、8rlcsybg2hhm→type=2(Collection)，皆合。

**MachineID 之分配**：2000–2047 全庫未用（實測 119 個在用者最大 1977），
故取 2000 予協調者、2001–2009 予九道。如此鑄出之 id 與上游生成器**永不相撞**，
且日後一望而知何者出自複查期間。
"""
import os, sys, time, json, argparse

A = "0123456789abcdefghijklmnopqrstuvwxyz"
TYPE = {0: "Book", 2: "Collection", 3: "Work", 4: "Entity"}
FAMILY = {"Book": "Book", "Collection": "Collection", "Work": "Work", "Entity": "Entity"}
# 機器號只有 11 位（0～2047）。2026-11-13 改號：原 u3a子 2071、u3a叢甲 2075、u3a叢乙 2079、
# u5作者 2087、splitent／a11nlc55 2083、dunhuang 2095、l4 2110、l3fangzhi 2133 皆 >2047，
# machine<<8 溢出進時戳位，已鑄 id 解析成機器號 23／27／31／39／35／47／62／85、時戳 +1 秒
# （id 本身合法、全庫無重號，不改；分配見 ai-team domain/專名/規劃/機器號分配表-2026-11-13.md）。
# 新號取自備用池 1940～1948；2000 以上無空號。
LANE_MACHINE = {
    "coordinator": 2000, "shanggu": 2001, "weijin": 2002, "nanbeichao": 2003,
    "suitang": 2004, "song": 2005, "liaojinyuan": 2006, "ming": 2007,
    "qing": 2008, "undated": 2009,
    "silas": 2018,
    "a31": 2011,       # A31 新开一部书建 Work／Book（2026-10-26）
    "dedup23": 2035,   # 去重方案部分 2.3 新建作者 Entity（2026-10-25）
    "dedup23乙": 2039,  # 2.3 份 1（乙）；三份并行同秒鑄號會撞，故分車道（2026-10-26）
    "dedup23丙": 2043,  # 2.3 份 2（丙）
    "u3a子": 1940,     # U3-a 子部补挂作者实体新建人物（2026-11-01）
    "u3a叢甲": 1941,    # U3-a 叢書部补挂作者实体新建人物·甲份（2026-11-01）；乙份 2079
    "u3a叢乙": 1942,   # U3-a 叢書部乙份补挂作者实体新建人物（2026-11-01；甲份用 2075）
    "u5作者": 1943,     # U5 补挂作者实体新建人物（2026-11-02）
    "splitent": 1944,  # 拆分混了同名人的作者实体（A11，2026-11-02）
    "dedup3a": 2023,   # 去重方案部分3a 串（2026-10-25 拆混記錄）
    "resA7": 2031,     # 馆藏资源计划 A7 缺 Work 建条（2026-10-26）
    "resHarvard": 1990,  # 馆藏资源 哈佛燕京缺 Work 建条与挂接（2026-12-02）
    "resA2": 2047,
    "a11nlc55": 1945,  # A11 国图疑挂错55条复核，新建家譜/方志 Work（2026-11-02）
    "l1xuxiu": 2015,   # A11 L1 續修四庫提要未命中新建 Work（2026-11-12）
    "l3fangzhi": 1948,   # L3 方志总目提要录入（2026-11-12）
    "dunhuang": 1946,  # A11 敦煌遺書录入（2026-11-11）
    "a11-sjj-book": 1935,  # A11 十三經縱向補全 Book 層補建（2026-11-15）
    "a11-shisanjing": 1931,  # A11 十三经纵向补全缺口建 Work（2026-11-15）
    "a11-laozi": 1932, # A11 十三经纵向补全·老子缺口建 Work（2026-11-15；与 dzj 同号，靠同秒序号错开）
    "l4": 1947,        # L4 目錄書拆分：缺失目錄書 Work（2026-11-12）
    "a11-sjj-foreign-a": 1925,  # A11 十三經縱向補全·外國1912前 Work（周易/尚書/毛詩/公羊/穀梁/爾雅，2026-11-15）
    "a11-sjj-misc": 1933,  # A11 十三經縱向補全·其餘諸經缺 Work 建條（周易／尚書／毛詩／儀禮／禮記／左傳／穀梁／孝經，2026-11-15）
    "a11-sjj-coll": 1934,  # A11 十三经纵向补全：丛编 Collection 补建与成员挂接（2026-11-15）
    "a11-sjj-members": 1929,  # A11 十三经纵向补全：丛编成员待办（无求备斋等）补建 Work／Book 与挂接（2026-11-15）
    "a11-sjj-foreign-c": 1927,  # A11 十三經縱向補全·外國 1912 前（老子 CiNii 候補＋論語／周禮／儀禮／禮記／左傳，2026-11-15）
    "l0split": 1920,  # A11 L0 第十五轮混条拆分新建 Work（2026-11-15）
    "a11-pianmu": 1921,  # A11 单篇诗文：单篇 Work（2026-11-14 试点起）
    "dzj": 1932,       # A11 大藏經作品与版本补全（CBETA 大正藏／卍續藏等，2026-11-15）
    "a11-sjj-foreign-b": 1926,  # A11 十三經縱向補全·外國 1912 前 孝經／孟子（2026-11-15）
    "wake-a": 1936,  # A11 和刻本日本馆藏专项（2026-11-15）
    "wake-b": 1937,  # A11 和刻本日本馆藏专项（2026-11-15）
    "wake-c": 1938,  # A11 和刻本日本馆藏专项（2026-11-15）
    "wake-d": 1939,  # A11 和刻本日本馆藏专项（2026-11-15）
    "wake-e": 1930,  # A11 和刻本日本馆藏专项（2026-11-15）
    "wake-f": 1928,  # A11 和刻本日本馆藏专项（2026-11-15）
    "wake-g": 1916,  # A11 和刻本日本馆藏专项（2026-11-15）
    "wake-h": 1917,  # A11 和刻本日本馆藏专项（2026-11-15）
    "a11-sjj-book-cn": 1915,  # A11 十三經縱向補全·中國傳世重要版本 Book 層（2026-11-15；1924 已被先唐文領用，改 1915）
    "fangzhi": 2019,   # 去重方案方志-并 拆混記錄新建（2026-10-26）     # 馆藏资源计划 A7 留下的 NDL 新书建条（A2 线程，2026-10-26）
    # —— 以下 2026-11-16 自 ai-team「机器号分配表」并入：自此本表是唯一登记处 ——
    "a11-bookpart": 1930,  # A11 Book 层分册（2026-11-13，6 条；与 wake-e 同号，已退役）
    "a11-b35": 1955,   # A11 殿本总目 b35 被引书名新建 Work（2026-11-13）
    "a11-pm-qts": 1922, "a11-pm-qtw": 1923, "a11-pm-xtw": 1924, "a11-pm-xuan": 1919,  # 单篇诗文分线（2026-11-15）
    "a11-pm-sjy": 1918,   # 单篇诗文 宋金元别集（2026-11-15）；11-16 与朝鲜文集借号撞出 1,800 重号，已退役
    "a11-pm-sjy2": 1916,  # 单篇诗文 四库本宋金元别集（2026-11-16）；与 wake-g 同号，只许 Work／Entity
    "a11-pm-sc": 1901,    # 单篇诗文 宋以后名家别集／总集（2026-11-15）
    "a11-pm-kr": 1910,    # 单篇诗文 朝鲜文集重铸与后续（2026-11-16）
    "a12-o1": 1966, "a12-o2": 1967, "a12-o3": 1968, "a12-o4": 1969, "a12-o5": 1970, "a12-o6": 1971,
    "a12-l1": 1972, "a12-l2": 1973, "a12-p2": 1974, "a12-p3": 1976, "a12-x1": 1978, "a12-x2": 1979,
    "a12-p4": 1980, "a12-p5": 1981, "a12-p7": 1982, "a12-l5": 1983, "a12-p10": 1951,
    "a12-2i": 1905, "a12-o7": 1959, "a12-b33": 1957, "a12-q3": 1958, "a12-l8": 1956, "a12-l5b": 1954,
    "a12-l7": 1949, "a12-b28": 1953, "a12-l6": 1952,
    "a12-seal": 1960,  # A12 印章／印主補建（2026-12-04 登記；只鑄 Entity）
    "a12-m14": 1984,   # A12 正史列傳 M14 清（清史稿列傳；諸王傳、待裁補建）（2026-12-04 登記；1984 自 10-26 起即為本欄用號，全庫現有 1984 號 id 皆本欄所鑄）
    "a12-o9": 1938, "a12-b55": 1938, "a12-o11": 1938,  # 与 wake-c 同号（Book／Entity 分开）；三条 Entity 线互相同号，只留 o11
    "a12-b56": 1939, "a12-2h": 1937, "a12-b51": 1936,   # 与 wake-d／b／a 同号，只许 Entity
    "yishu-yinshu": 1961,  # 佚书调研：《太平御覽》等引书目中库里没有的佚书新建 Work（2026-12-01）
    "a12-l9": 1901,   # 地名尾巴清扫（2026-11-15，192 条）；与 a11-pm-sc 同号，已退役
    "a12B26": 1913,  # A12 b26 史記文淵閣本庫無專名補建人物（2026-12-04 登記；領前實掃全庫 Entity 1913 為 0 條；只鑄 Entity）
    "a12-place-gap": 1907,  # A12 地名缺口：清史稿直隸廳等缺條補建（2026-12-04；領前實掃全庫 1907 為 0 條）
    "sj-place": 1964,   # SJ 史记专名复核：库无地名补建（2026-12-04 登記；領前實掃全庫 1964 為 0 條；只鑄 Entity）
    "a12-reign": 1909,   # A12 年號補建（漢文景前元／後元等；2026-12-04 登記；領前實掃全庫 1909 為 0 條）
    "qtw-people": 1963,   # 全唐文 001–060 库无同名3–4字完整人名新建（2026-12-04；领前实扫全库 1963 为 0 条）
    "song-r2-author": 1965,  # 宋代精整第二轮·作者：据經義考等补撰人时新建人物（2026-12-04 登記；領前實掃全庫 Entity 1965 號為 0 條；1964 已被 sj-place 領用）
    "a12-dz": 1902,   # A12 殆知閣清人傳記選編等：新建人物與缺 Work（2026-12-06 登記；領前實掃全庫 Entity、Work 1902 皆為 0 條；只鑄 Entity／Work）
    "a12-xz": 1906,   # A12 國朝獻徵錄傳主補建明人（2026-12-07 登記；領前實掃全庫 1906 為 0 條；只鑄 Entity）
    "sgz-ver": 1881,   # A11 三國志版本補建 Book（2026-12-18 登記；領前實掃全庫 1881 為 0 條；只鑄 Book）
    "kr5-daozang": 1890,  # A11 Kanripo KR5 道藏入库：库无同题 Work 的 Kanripo 道藏书补建 Work（2026-12-11 登記；領前實掃全庫 1890 為 0 條；只鑄 Work）
    "kr6-fozang": 1911,   # Kanripo KR6 佛藏：库里没有的佛典新建 Work（2026-12-11 登記；領前實掃全庫 1911 為 0 條；只鑄 Work）
    "a12-sgzsj": 1908,   # A12 三國志／史記未命中清單：庫無人物補建（2026-12-23 登記；領前實掃全庫 Work／Entity／Book／Collection 1908 為 0 條；只鑄 Entity）
    "hhs-names": 1847,   # 後漢書專名重驗：庫無人物、官名、地名補建（2026-12-24 登記；領前實掃全庫 Entity／Work／Book 1847 為 0 條；只鑄 Entity）
    "model-hanshu": 1894,   # Model 漢書專名重驗：庫無人物、地名、官名補建（2026-12-25 登記；領前實掃全庫 Work／Entity／Book／Collection 1894 為 0 條；只鑄 Entity）
    "model-sanguozhi": 1895,   # Model 三國志專名重驗：庫無人物、地名、官名補建（2026-12-25 登記；領前實掃全庫 1895 為 0 條；只鑄 Entity）
    "model-shiji": 1896,   # Model 史記專名重驗：庫無人物、地名補建（2026-12-25 登記；領前實掃全庫 Entity／Work／Book／Collection 1896 為 0 條；只鑄 Entity）
    "model-quantangwen": 1899,   # Model 全唐文 001–060 專名重驗：庫無人物、地名、官名補建（2026-12-25 登記；領前實掃全庫 Work／Entity／Book／Collection 1899 為 0 條；只鑄 Entity；鑄畢已退役，號讓予 model-xiaoshu）
    "model-quantangwen2": 1898,   # Model 全唐文 061–120 專名補標：庫無人物、地名、官名補建（2026-12-25 登記；領前實掃全庫 Work／Entity／Book／Collection 1898 為 0 條；只鑄 Entity）
    "model-xiaoshu": 1899,   # Model 北行日錄／朱楓林集／康熙字典專名重驗：庫無人物、地名、官名補建（2026-12-25 登記；領前實掃全庫 Entity／Work／Book／Collection 1899 為 0 條；只鑄 Entity）
    "model-zongmu": 1892,   # Model 四庫全書總目專名重驗：庫無地名補建（2026-12-25 登記；領前實掃全庫 Entity／Work／Book／Collection 1892 為 0 條；只鑄 Entity）
    "a11-jinshi": 1904,  # A11 金石简帛等非书籍载体：原石／原器 Book 与新出碑志 Work（2026-11-30；领前实扫全库 1904 为 0 条）
}

# ---- 登记规矩（2026-11-16 起强制，起因：朝鲜文集借用 a11-pm-sjy 车道号，与後村集并行铸号撞出 1,800 个重复 id）----
# 1. 本表（LANE_MACHINE）是**唯一**登记处。新车道先在这里加一行、PR 合进 main，再开铸。
#    脚本里临时写 `mintid.LANE_MACHINE['x']=n` 只有在 (x, n) 与本档一致时才放行，否则 mint() 直接中止。
# 2. 一车道一串：别的串不许借用你的车道名。
# 3. 同号只许「类型不相交」：id 里带类型位，同机器号的 Work 与 Book 永不相撞。
#    同号的车道必须在 LANE_KINDS 里写明各自铸哪些类型，且互不重叠；退役车道（RETIRED）不再参与、也不许再铸。
# 4. 最后一道网：CI（.github/workflows/id-unique.yml → scripts/check-dup-ids.py）对全库查重复 id 与本表冲突。
LANE_KINDS = {
    "sgz-ver": {"Book"},
    "kr5-daozang": {"Work"},
    "wake-a": {"Book"}, "wake-b": {"Book"}, "wake-c": {"Book"}, "wake-d": {"Book"},
    "wake-e": {"Book"}, "wake-f": {"Book"}, "wake-g": {"Book"}, "wake-h": {"Book"},
    "a11-pm-sjy2": {"Work", "Entity"},
    "sj-place": {"Entity"}, "song-r2-author": {"Entity"}, "qtw-people": {"Entity"}, "a12-seal": {"Entity"}, "a12B26": {"Entity"}, "a12-o11": {"Entity"}, "a12-b56": {"Entity"}, "a12-2h": {"Entity"}, "a12-b51": {"Entity"}, "a12-dz": {"Entity", "Work"}, "a12-xz": {"Entity"}, "a12-sgzsj": {"Entity"}, "model-hanshu": {"Entity"}, "model-sanguozhi": {"Entity"}, "model-shiji": {"Entity"}, "model-xiaoshu": {"Entity"}, "model-quantangwen": {"Entity"}, "model-quantangwen2": {"Entity"}, "hhs-names": {"Entity"}, "kr6-fozang": {"Work"}, "model-zongmu": {"Entity"},
}
RETIRED = {
    "a11-pm-sjy", "a11-bookpart", "a11-laozi", "a12-l9", "a12-o9", "a12-b55", "model-quantangwen",
}
_REGISTERED = dict(LANE_MACHINE)   # 导入时的快照；运行时注入的车道以此为准核对


def lane_conflicts():
    """在役车道之间的冲突：同机器号且类型集合相交。回 [(lane1, lane2, machine, 相交类型)]。"""
    allk = set(FAMILY)
    act = [(l, m) for l, m in _REGISTERED.items() if l not in RETIRED]
    out = []
    for i, (l1, m1) in enumerate(act):
        for l2, m2 in act[i + 1:]:
            if m1 == m2:
                inter = LANE_KINDS.get(l1, allk) & LANE_KINDS.get(l2, allk)
                if inter:
                    out.append((l1, l2, m1, sorted(inter)))
    return out


def b36(n):
    if n == 0:
        return "0"
    s = ""
    while n:
        n, r = divmod(n, 36)
        s = A[r] + s
    return s


def dec(s):
    n = 0
    for c in s:
        if c not in A:
            raise ValueError("非 base36 之字：%r（id 不得含大寫）" % c)
        n = n * 36 + A.index(c)
    return n


def parse(i):
    """拆一個 id。回 dict；type_name 為 None 表落在保留位（0/1/5/6/7 之保留者）。"""
    raw = dec(i)
    if raw >= 2 ** 63:
        raise ValueError("raw >= 2^63，sign bit 被置位：%s" % i)
    t = (raw >> 59) & 7
    return {
        "id": i, "raw": raw, "status": (raw >> 62) & 1, "type": t,
        "type_name": TYPE.get(t), "ts": (raw >> 19) & ((1 << 40) - 1),
        "machine": (raw >> 8) & 2047, "seq": raw & 255,
    }


def idtype(i):
    """**坑 61 之解**：一個 id 是 Work 還是 Collection、Entity、Book，id 自己說了算。

    凡欲對一串 id 做「查不到就刪」之事者，**先叫這個函式**——
    庫有五個 id 空間，「不在 Work 表裡」不等於「不存在」。
    回 'Work'/'Book'/'Collection'/'Entity'，或 None（保留位／不可解）。
    """
    try:
        return parse(i)["type_name"]
    except Exception:
        return None


def _existing_ids():
    seen = set()
    for fam in ("Work", "Entity", "Book", "Collection"):
        if not os.path.isdir(fam):
            continue
        for root, _d, files in os.walk(fam):
            for f in files:
                if f.endswith(".json") and "-" in f:
                    seen.add(f.split("-", 1)[0])
    return seen


def mint(kind="Work", lane="coordinator", n=1, status=0):
    """鑄 n 個新 id。同一秒之內以 sequence 遞增，逾 255 則等下一秒。"""
    ty = {v: k for k, v in TYPE.items()}[kind]
    machine = LANE_MACHINE.get(lane)
    if machine is None:
        raise SystemExit("未知車道 %r；可用：%s" % (lane, "、".join(LANE_MACHINE)))
    if _REGISTERED.get(lane) != machine:
        raise SystemExit("車道 %r（機器號 %r）未在 mintid.py 的 LANE_MACHINE 登記（或號與登記不符）。"
                         "先在 mintid.py 加一行並合進 main，再鑄；別借用他串的車道。" % (lane, machine))
    if lane in RETIRED:
        raise SystemExit("車道 %r 已退役（RETIRED），不許再鑄；請另領新號。" % lane)
    if kind not in LANE_KINDS.get(lane, set(FAMILY)):
        raise SystemExit("車道 %r 只許鑄 %s，不許鑄 %s（同號他道在用）。" % (lane, "／".join(sorted(LANE_KINDS[lane])), kind))
    clash = [c for c in lane_conflicts() if lane in c[:2] and kind in c[3]]
    if clash:
        raise SystemExit("車道 %r 與 %r 同用機器號 %d 且都可鑄 %s，會撞號；先在 LANE_KINDS／RETIRED 裡分開。"
                         % (clash[0][0], clash[0][1], clash[0][2], kind))
    if not 0 <= machine < 2048:
        raise SystemExit("車道 %r 機器號 %r 超出 11 位（0～2047），會溢出進時戳位" % (lane, machine))
    used = _existing_ids()
    out, seq = [], 0
    ts = int(time.time())
    while len(out) < n:
        if seq > 255:
            time.sleep(1.0)
            ts = int(time.time())
            seq = 0
        raw = (status << 62) | (ty << 59) | ((ts & ((1 << 40) - 1)) << 19) | (machine << 8) | seq
        seq += 1
        i = b36(raw)
        # 坑：曾誤斷「合法 id 必 12 位」——Book（type=0）之 Official raw 不受
        # type／status 位貢獻，數值天然較小，常編出 10 位；此斷言逢 Book 必中止。
        # id 長度隨 type／status／時戳漂移，非定長，真正該驗的是編解碼往返一致。
        if dec(i) != raw:
            raise SystemExit("鑄出之 id 編解碼往返不一致（%s），中止" % i)
        if i in used:          # 理論上不可能（machine 段獨佔），仍驗
            continue
        used.add(i)
        out.append(i)
    return out


def path_for(i, name, family=None):
    """記錄檔之路徑：<Family>/<倒三>/<倒二>/<倒一>/<id>-<name>.json（非索引之分片規則！）"""
    fam = family or idtype(i)
    if not fam:
        raise ValueError("無法自 id 判其型：%s" % i)
    return os.path.join(FAMILY[fam], i[-3], i[-2], i[-1], "%s-%s.json" % (i, name))


def shard(i):
    """索引分片鍵：h=0; h=(h*31+ord(c))&0xFFFFFFFF; '0123456789abcdef'[h%16]

    **與 path_for 之「倒三位」是兩條不同之規則，切勿混用**（坑 42、坑 50）。"""
    h = 0
    for c in i:
        h = (h * 31 + ord(c)) & 0xFFFFFFFF
    return "0123456789abcdef"[h % 16]


def main():
    ap = argparse.ArgumentParser(description="鑄 id／辨 id 之型")
    ap.add_argument("--type", default="Work", choices=sorted(TYPE.values()))
    ap.add_argument("--lane", default="coordinator")
    ap.add_argument("-n", type=int, default=1)
    ap.add_argument("--parse", metavar="ID", nargs="+", help="拆已有之 id，印其型與時戳")
    a = ap.parse_args()
    if a.parse:
        import datetime
        for i in a.parse:
            try:
                p = parse(i)
                unit = "ms" if p["status"] else "s"
                t = (datetime.datetime.utcfromtimestamp(p["ts"] / (1000.0 if p["status"] else 1.0))
                     .isoformat())
            except Exception as e:
                print("%-14s 解不開：%s" % (i, e)); continue
            print("%-14s %-11s %-8s ts=%s(%s) machine=%-5d seq=%-3d 檔=%s 索引分片=%s"
                  % (i, p["type_name"] or "保留位%d" % p["type"],
                     "Draft" if p["status"] else "Official", t, unit,
                     p["machine"], p["seq"],
                     "%s/%s/%s/%s/" % (p["type_name"], i[-3], i[-2], i[-1]) if p["type_name"] else "?",
                     shard(i)))
        return
    for i in mint(a.type, a.lane, a.n):
        print(i)


if __name__ == "__main__":
    main()
