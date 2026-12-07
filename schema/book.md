# Book（版本）

一部作品的一个具体版本、藏本或数字化本。**Book 是「它属于哪部作品」「它收在哪个丛编」这两条关系的唯一存储侧**：Work 页的版本列表、丛编页的成员列表都由 build 从 Book 反查。

字段表体例见 [README.md §八](README.md#八字段表体例)；共用对象见 [common.md](common.md)。实测为 2026-11-03 正式库全量普查（Book 402,956 条；草稿库已清空，只剩指向正式库的引用桩）。各字段条数不在本档写死，用 `schema/check_schema.py --json` 或 `profile.py` 现查。

---

## 一、字段表

| 字段 | 类型 | 必填 | 性质 | 含义 | 取值 | 谁写 | 例 |
|---|---|---|---|---|---|---|---|
| `id` | string | 必填 | 原生 | 记录 id | base36 小写；正式库 10 字符、草稿库 13 字符（见 README §四） | bim | `"988g9cugwd"` |
| `type` | string | 必填 | 原生 | 记录类型 | 恒为 `"book"` | bim | `"book"` |
| `schema_version` | integer | 必填 | 原生 | 记录格式版本 | 恒为 `1` | bim | `1` |
| `title` | string | 必填 | 原生 | 版本题名 | 自由文本，繁体 | 录入 | `"周易正義"` |
| `work_id` | string | 必填 | 原生 | 所属作品（**Work↔Book 的唯一存储侧**） | Work id；草稿 Book 可指正式 Work | 录入 | `"1evl7l48e27ls"` |
| `edition` | string | 可选 | 原生 | 版本名（文献学意义上「这是哪一个本子」） | 自由文本；不写成 `version`。**空串不写；与 `edition_type` 完全相同（如只有「稿本」）也不写** | 录入 | `"清乾隆間寫文淵閣四庫全書本"` |
| `edition_type` | string | 可选 | 原生 | 版本类型 | 13 值闭集，见 [§二](#edition_type)；推不出不写 | 录入 | `"刻本"` |
| `carrier` | string | 可选 | 原生 | 载体类：本条是非书册的实物载体时写（原石、铜器、甲骨、简帛、墨迹） | 8 值闭集，见 [§二·附](#carrier载体类)；书册不写 | 录入 | `"原石"` |
| `dating` | object | 可选 | 原生 | 刊刻／抄写年代 | 见 [common.md〈dating〉](common.md#六dating-与-publication_info) | 录入 | `{"era":"宋","reign":"紹熙","year":1193,"certainty":"inferred","source":"edition","basis":"…"}` |
| `publication_info` | object | 可选 | 原生 | 出版信息（Book 只有 `details`／`publisher`／`place`／`place_id`；年代已并入 `dating`，S2-L） | 见 common.md；`place_id` 见〈common.md〈publication_info〉〉 | 录入 | `{"details":"刊刻者：京師嫏嬛別館"}` |
| `contained_in` | array<object> | 可选 | 原生 | 收在哪些丛编（**Book∈Collection 的唯一存储侧**） | 每项 `{id, volume_index?, details?, sub_items?}`，见 [§三](#三contained_in) | 录入 | `[{"id":"8rl…","volume_index":[7,8],"sub_items":["周易略例"]}]` |
| `authors` | array<Author> | 可选 | 原生 | 版本层的责任者（刻者、批点者、序跋者等） | 见 common.md；**`role` 必填** | 录入 | |
| ~~`juan_count`~~ | | | | 已删（S2-N 计量合一）：数与单位在 `measures[]`，卷数由 build 取 `measures` 里第一个 `unit=卷` 的项派生 | | | |
| `measures`、`measure_info` | — | 可选 | 原生 | `measures` 是计量的**唯一结构化真源**（`[{number, unit}]`，主计量排第一）；`measure_info` 是总目原文，保留 | 见 common.md〈计量〉 | 录入 | `[{"number":10,"unit":"卷"}]` |
| ~~`volume_count`~~ | | | | 已删（S2-N），并入 `measures`（`unit=冊`） | | | |
| `page_count` | object | 可选 | 原生 | 页数 | `{number, description?, source?}` | 录入 | |
| `provenance` | array<object> | 可选 | 原生 | 馆藏：现藏机构＋索书号＋藏印 | 见 [§四](#provenance馆藏) | 录入 | |
| `physical_description` | object | 可选 | 原生 | 版本学著录：行款、装帧、尺寸、品相 | 见 [§五](#physical_description) | 录入 | |
| `base_edition` | array<object> | 可选 | 原生 | 底本／配补／参校（只在后出者一侧） | 见 [§六](#base_edition) | 录入 | |
| `lineage` | object | 可选 | 原生 | 版本源流（只在后出者一侧） | 见 [§七](#lineage) | 录入 | |
| `location_history` | array<object> | 可选 | 原生 | 递藏史、知见藏本。**两种形状，不要混写**：①知见藏本＝`{location, item_id?, url?, note?, source?, acckey?}`（130 项，《中國通俗小說書目》类著录）；②递藏事件＝`{name, description?, note?, source?}`（61 项） | 每项键见左；详情页两种都显示 | 录入 | |
| `description` | Description | 可选 | 原生 | 介绍 | 见 common.md | 录入 | |
| `additional_titles` | array<string｜object> | 可选 | 原生 | 版本异名（字符串）与附刻之书（对象 `{book_title, type:"附刻"}`，原 `attached_texts`） | 项是字符串＝异名；或对象 `{book_title, type}`，`type` 现只有 `附刻`（本版本附带刻印的其他书） | 录入 | |
| `indexed_by` | array<IndexEntry> | 可选 | 原生 | 按版本著录的书目（如通俗小说书目） | 见 common.md〈IndexEntry〉 | 录入 | |
| `resources` | array<Resource> | 可选 | 原生 | 外部资源 | 见 common.md；`id` 可取 `wikisource`（维基文库页面，`types:["text"]`） | 录入 | |
| `resource_groups` | object | 可选 | 原生 | 资源组说明 | 见 common.md | 录入 | |
| `related_books` | array<object> | 可选 | 原生 | 非源流的关联（合刊、兄弟本、同版……），无向 | 项为对象 `{book_id, relation?, confidence?, evidence?}`（原字符串写法与 `lineage.related_to` 已并入）；每对只存一侧，「同版」存副本一侧指向代表本。带 `relation` 的项同时是版本图的无向边 | 录入（V07 把关） | `[{"book_id":"96mid1ogzk","relation":"同版"}]` |
| `external_ids` | object | 可选 | 原生 | 外部编号：著录号、馆藏号。实物载体靠它认身份、去重、对接外库 | 键闭集，值为字符串原文照录：`zhsy_id` 中華再造善本号；`jicheng`《殷周金文集成》号；`mingtu`《商周青銅器銘文暨圖像集成》号；`heji`《甲骨文合集》号；`npm` 臺北故宮文物统一编号；`kyoto_takuhon` 京大人文研石刻拓本编号；`ihp_rub` 史語所拓片登录号；`nlc_rubbing` 國圖碑帖编号。加新键先改本表与 JSON Schema（顶层 `zhsy_id` 已于 2026-11-03 并入此处，1,324 档） | 录入 | `{"jicheng": "02841"}` |
| `metadata` | object | 可选 | 原生 | 来源系统原始字段透传，不规范化 | 实测键：`npm_acckey`、`nlc_bid`、`nlc_call_number`、`harvard_drs`、`hollis_id`、`harvard_call_number`。故宫统一编号 `npm_item_id` 已并入 `provenance[].call_number`，不再在此重复 | 录入 | `{"npm_acckey":"…"}` |
| `sources` | array<Source> | 可选 | 原生 | 数据来源 | 见 common.md | 录入 | |
| `merged_into` | string | 墓碑 | 原生 | 本条已并入哪一个 Book | 记录 id。**只在墓碑上**；墓碑是过渡状态，稳定后由 `purge-tombstones` 整体删，**正式库现存 0 条**（见 CHANGELOG）；墓碑存续期间只留 `schema_version／id／type／title／work_id／merged_into／merged_basis／revision／revised_at`；网站 `/item/<id>` 308 到 keeper | bim、录入 | |
| `ai_note` | — | 可选 | 原生 | 共通字段 | 见 common.md | 录入 | |
| `todo`、`review`、`appendix`、`zhsy_retrieved_at` | — | **不写** | 已删 | 2026-11-03 实测 0 条（appendix 仅 1 条，已并入 `ai_note`），已从 JSON Schema 删除（写了会报 unknown-field） | | | |
| `revision`、`revised_at` | string | `revision` 正式库必填 | 原生 | 共通字段 | 见 common.md | bim | |
| `_has_text`、`_has_collated` | boolean | 可选 | 已删 | 有全文／有整理本；源档不再写，产物 `_has_text`／`_has_collated` 由 build 从 resources＋book-text 推（check_v2 V01 报） | 见 [legacy.md](legacy.md) | build | |
| 其余 `_` 起首 | — | **源档不写** | 派生 | `_work`、`_collections`、`_related`、`_lineage_refs`、`_derived_by`、`_has_image` 等 | 见 [derived.md](derived.md) | build | |

### 示例

```json
{
  "schema_version": 1,
  "id": "11q0000000abc",
  "type": "book",
  "title": "周易正義",
  "work_id": "1evl7l48e27ls",
  "edition": "清乾隆間寫文淵閣四庫全書本",
  "edition_type": "抄本",
  "dating": {"era": "清", "reign": "乾隆", "certainty": "attested", "source": "edition", "basis": "…"},
  "contained_in": [{"id": "8rl…", "volume_index": [7, 8], "sub_items": ["周易略例", "考證"]}],
  "resources": [{"id": "wikisource", "name": "維基文庫", "url": "https://zh.wikisource.org/wiki/周易正義_(四庫全書本)", "types": ["text"]}],
  "revision": "1.0.0"
}
```

**`edition` 与 `sources[].version` 是两回事**：`Book.edition`＝版本名；`sources[].version`／`processor_version`＝处理程序版本号（如 `"1.0"`），与书无关。曾有 276 条误写作 `version`，已归并。

---

## 二、`edition_type`

13 值闭集，推不出者**留空不写**（不设「不詳」占位值）：

| 值 | 说明 |
|---|---|
| `刻本` | 雕版印本（刊本、刻本、覆刻、翻刻等） |
| `抄本` | 钞本、写本 |
| `稿本` | 稿本 |
| `活字本` | 活字、聚珍 |
| `石印本` | 石印 |
| `油印本` | 油印、蠟紙油印、鐵筆謄印（多见于民國至建国后的内部印本、方志稿） |
| `曬印本` | 曬印、曬藍、藍曬（以感光方式複制的印本） |
| `鉛印本` | 铅活字排印；「排印」技法两可，光绪、宣统以后或纪年不详而明写「民國」者归此 |
| `影印本` | 影印、景印 |
| `套印本` | 套印 |
| `拓本` | 拓本 |
| `印刷本` | 现代出版社出版、非铅印的印本（胶印、平版、数码印刷）；与 `鉛印本` 之别在印刷技法非活铅字排版 |
| `其他` | 以上皆不合者 |

出土简帛整理本、碑刻残石、只有一个「清」字之类无法判别者留空，不强塞入某一类。2026-11-03 正式库实测（共 241,658 条有值）：刻本 142,807、抄本 49,489、活字本 13,318、鉛印本 12,445、稿本 10,525、石印本 7,383、影印本 4,312、套印本 756、印刷本 288、油印本 178、拓本 117、其他 31、曬印本 9。另有约 5.4 万本 `edition` 非空而未填 `edition_type`，属录入覆盖率问题。

### `carrier`（载体类）

2026-11-30 加（用户定）。一篇文本的实物载体不是书册时，这件实物仍建 Book（挂所属 Work），用 `carrier` 标明是什么；`edition_type` 留空。缺省即书册，书册不写本字段。

| 值 | 含义 | 例 |
|---|---|---|
| `原石` | 碑、墓誌、造像、摩崖、石經等刻石原物（存佚不论，已佚在 `description` 说明） | 九成宮醴泉銘原石 |
| `原器` | 有铭的铜器等器物 | 毛公鼎 |
| `甲骨` | 刻辞甲骨（一片一条；缀合后的一版是 Work） | |
| `簡牘` | 竹木简牍（一篇一组简一条，不逐枚建） | 清華簡《繫年》 |
| `帛書` | 帛书 | 馬王堆帛書《五星占》 |
| `墨跡` | 墨迹原件（法书、手札、写卷以外的单件墨迹） | 祭姪文稿 |
| `磚瓦陶` | 砖、瓦当、陶器上的文字 | |
| `其他` | 以上皆不合的实物（木匾、玉册、印陶等） | |

- 拓片、拓本集不用本字段，仍是 `edition_type: "拓本"`。馆藏普通拓片不逐张建 Book，作原石那条 Book 的 `resources`；有版本学意义的旧拓（宋拓、明拓）才单建 Book，`lineage` 指原石。
- 敦煌写卷等写本沿用 `edition_type: "抄本"`，不写 `carrier`。
- 著录号写 `external_ids`；尺寸、存佚状况写 `physical_description.dimensions`／`condition`，书体与行款写 `leaf_style`；撰、書、篆額、刻等责任者写 `authors[].role`。

---

## 三、`contained_in`

| 字段 | 类型 | 必填 | 含义 | 取值 | 例 |
|---|---|---|---|---|---|
| `id` | string | 必填 | 丛编 id | Collection id | `"8rlcsybg2hhl"` |
| `volume_index` | integer｜array<integer>｜string | 可选 | 册次 | 整数、整数数组或原文字符串 | `[1, 2]` |
| `order` | integer（≥1） | 可选 | 本书在丛编原书中的次序（build 据以排序，派生为 `ord`） | 正整数；取代旧写法 `details: "叢編原序 N"`（数据已于 2026-11-04 迁完，build 只认本字段） | `15` |
| `details` | string | 可选 | 说明 | 自由文本（不再承载原序，原序见 `order`） | |
| `section` | string | 可选 | 本书在**这个丛编**里的部类（已取代原顶层 `section`，顶层已删除） | 丛编自身的部类名，原文照录 | `"經部/易類"` |
| `sub_items` | array<string> | 可选 | 本书在**这个丛编**里附带的子目 | 非空字符串数组 | `["周易略例"]` |

`section`（部类）写在 `contained_in[]` 项里（每个丛编各一份）。丛编增减成员只改成员的 `contained_in`，不改丛编档，也不 bump 丛编的 `revision`。

---

## 四、`provenance`（馆藏）

```json
"provenance": [
  {"institution": "國立故宮博物院", "call_number": "故善012603", "source": "metadata.npm_item_id"}
]
```

| 字段 | 类型 | 必填 | 含义 | 取值 |
|---|---|---|---|---|
| `institution` | string | 必填 | 现藏机构 | 非空，繁体机构名 |
| `call_number` | string | 可选 | 索书号 | 非空字符串；未知则不写（不写空串） |
| `seals` | array<string> | 可选 | 藏印（著录原文） | 非空数组；无则不写 |
| `seal_marks` | array<object> | 可选 | 已识别并指向印章条的钤印，见下 | 非空数组，≤100 项 |
| `notes` | string | 可选 | 说明 | 非空字符串；无则不写 |
| `source` | string | 必填 | 本项据现行哪个字段、哪批数据回填，供覆核回查 | 如 `metadata.npm_item_id`；总目导入的写 `中國古籍總目 item/<16 位 id>`（现 87.9 万项） |

- 一书多藏本各一项。
- `seals`（字符串）＝著录原文，只读存档；`seal_marks`＝已识别并指向印章条的钤印。同一印两处都有是正常的，不算重复。
- `seal_marks[]` 项：`seal_id`（必填，指向 `subtype=seal` 的 Entity；不得指墓碑，墓碑须改指 `merged_into`）、`note`（可选）。同一 `provenance` 项内 `seal_id` 不得重复。校验码 B-S01…B-S04 见 `check_v2.py`；印章条被合并时，`seal_marks[].seal_id` 随之改指（`entity_merge.py`）。
- 现藏地即 `provenance[0].institution`（Book 已无 `current_location`，S2 第三批迁入）；与 `location_history`（递藏史）并存。
- 故宫 17,539 项由故宫统一编号（即索书号）机械回填，`seals` 按典藏号与故宫资料对照填入；回填后 `metadata.npm_item_id` 与 `call_number` 重复，已从 `metadata` 删去。总目导入的 87.9 万项馆藏著录没有索书号，只有 `institution` 与 `source`（占有 `provenance` 的 Book 的 86%）。
- **命名提醒**：本字段实为「现藏机构＋索书号」，文献学意义上的递藏传承（provenance）是 `location_history`。名字暂不改，见 S2 报告 §4。

---

## 五、`physical_description`

```json
"physical_description": {"leaf_style": "半葉十行行二十字，白口，四周雙邊，單黑魚尾", "binding": "線裝", "dimensions": "版框高21.5公分，廣15公分", "condition": "", "source": "…"}
```

| 字段 | 类型 | 必填 | 含义 |
|---|---|---|---|
| `leaf_style` | string | 必填（可空串） | 行款：半叶行数、每行字数、版心黑白口、边栏、鱼尾，**原样保留站方措辞，不挑词、不重排** |
| `binding` | string | 必填（可空串） | 装帧：线装、蝴蝶装、包背装、经折装…… |
| `dimensions` | string | 必填（可空串） | 尺寸，多为版框高广；「23.5x14.5公分」拆写为「版框高23.5公分，廣14.5公分」，不改序 |
| `condition` | string | 必填（可空串） | 品相：缺叶、虫蛀等 |
| `source` | string | 必填 | 本项据何而来（现行字段、哪批资料、或「description 原文抽取」） |

四个内容子字段（`leaf_style`、`binding`、`dimensions`、`condition`）**至少一项非空才写本对象**，否则整个字段不写。全是字符串，未知留空串。
回填须防「同一典藏号是一函多书的合订号」：须按书名唯一命中才取用，不可按文件读入顺序「后到盖前到」。

---

## 六、`base_edition`

所出之本（有向：本书←它）。2026-11 起这是 Book 上「所出之本」的**唯一**字段（原 `lineage.derived_from` 与 `dating.based_on` 已并入并删除；设计见 schema 审查 06 稿）。`relation` 加 `book_id`／`hypothetical_id` 的项同时是版本图的有向边；只有名字或没有 `relation` 的项是纯著录，不成边。

```json
"base_edition": [
  {"role": "底本", "relation": "翻刻", "name": "宋淳熙三年閩山阮氏種德堂巾箱本", "source": "dating.based_on+edition切分"},
  {"role": "底本", "relation": "過錄", "hypothetical_id": "h_zhi_sisi_dingben", "confidence": "consensus", "evidence": "题「脂砚斋凡四阅评过 / 庚辰秋月定本」", "source": "lineage.derived_from"},
  {"role": "配補", "book_id": "9897xxxxxxxx", "name": "…", "note": "…", "source": "lineage.derived_from"}
]
```

| 字段 | 类型 | 必填 | 含义 | 取值 |
|---|---|---|---|---|
| `role` | string | 必填 | 这个来源在本书里的用途 | `底本`｜`配補`｜`參校` |
| `relation` | string | 可选 | 怎么出来的，原文照录 | 自由文本（翻刻、影印、傳鈔、過錄、校改、刪節……）；与 `role` 是两个轴 |
| `book_id` | string | 可选 | 指库中已有 Book | 须存在，不得指本书自身 |
| `work_id` | string | 可选 | 只知其书未知其本时指 Work | 须存在 |
| `hypothetical_id` | string | 可选 | 假想祖本（已佚者），对应 Work `version_graph.hypothetical_nodes[].id` | `h_` 起首 |
| `name` | string | 条件必填 | 来源之名 | 三个 id 都没有时必填；有 id 时可省（读者取被指 Book 的 edition／title，免得过期） |
| `confidence` | string | 可选 | 把握 | `certain`｜`consensus`｜`probable`｜`disputed` |
| `evidence` | string | 可选 | 依据（文献、论断） | 自由文本 |
| `note` | string | 可选 | 按语 | 自由文本 |
| `source` | string | 必填 | 本项据何而来 | 实测：`dating.based_on+edition切分`、`lineage.derived_from` |

`book_id`、`work_id`、`hypothetical_id` 至多填一项。「谁以我为底本」不写，由 build 生成 `_derived_by`。

---

## 七、`lineage`

版本源流，写在后出者一侧。各 Book 的 `lineage` 由 build 汇成作品的版本图 `lineage/<work_id>.json`；Work 的 `version_graph` 管分组与显示。

| 字段 | 类型 | 含义 | 取值 |
|---|---|---|---|
| ~~`year`、`year_range`、`year_text`、`year_uncertain`~~ | | 已删（S2-L），并入 `dating`。原 `year_uncertain: true` 并入 `dating.year_uncertain` | |
| `status` | string | 存佚 | `extant`｜`fragment`｜`lost` |
| `extant_juan` | string | 现存卷回 | 自由文本 |
| `alias` | array<string> | 简称、俗称（如「甲戌本」） | |
| `note` | string | 说明 | |

「所出之本」见 §六 `base_edition`；非源流关联见 `related_books`；原 `category`（版本类别）并入 `edition_type`（对不上词表的原文在 `ai_note`）。

`related_books[]` 项 `relation: "同版"`：同一版（同一套版片所印）的另一部实体书。Book 仍一部一条；非代表的各部写一条指向代表本（资料最全、通常有影印者），代表本不写。网站作品页版本表据此把同版各部收在代表行下（bim `groupSameEdition`）。例：故宫藏三部殿本《欽定四庫全書總目》→ `96mid1ogzk`。
