# place（地名）

总览与子类型索引见 [../entity.md](../entity.md)。

## 真实示例

下列路径都是本仓真实文件（`tests/test_entity_examples.py` 逐条核实存在）。

| 示例 | 源档 | 演示什么 |
|---|---|---|
| 潼川府 `hixi4ugtgcn5` | [Entity/c/n/5/hixi4ugtgcn5-潼川府.json](../../Entity/c/n/5/hixi4ugtgcn5-潼川府.json) | 潼川府：一地一条＋14 段 `history` 沿革（梓州→梓潼郡→潼川府…）与 `modern` 今地对照 |
| 果州 `hixi5wawecy1` | [Entity/c/y/1/hixi5wawecy1-果州.json](../../Entity/c/y/1/hixi5wawecy1-果州.json) | 果州：多个 `alt_names`，同样 14 段沿革；演示换名与上级留空的写法 |

## 两层：跨朝条与朝代条

地名分两层，结构仿 office 的概念条／具体条（2026-10-25 定）：

- **朝代条**（`place_level: "concrete"`）：**某朝、某名、某级一条**，如「平陸縣（明）」「平陽府（明）」。顶层 `dynasty_ids` 必填；`history` 各段名与级都同 `primary_name`，只用来记朝内上级的变动（如由府属改直隶州属就拆段）；上级 `parent_id` 只指**同朝**的朝代条。朝内改名或升降（州升府、县降镇）另立一条朝代条，在后一条的 `predecessors` 写 `{"id": 前一条, "kind": "改置", "year": …}`。每段 `note` 录正史地理志等原典原文与卷次。人物籍贯（`native_place_entity_id`）知道朝代时宜指朝代条。
- **跨朝条**（`place_level: "concept"`，缺省即此）：不带顶层朝代，串起一地历代的名称与隶属变迁，就是下文「一地一条＋沿革」的写法；现有各条都是跨朝条。跨朝条沿革段的 `parent_id` 只指跨朝条。朝代条以 `concept_id` 挂到它所属的跨朝条，反查由 build 派生 `_concretes`（按起年排）。

先有朝代条、后补跨朝条也可以：朝代条的 `concept_id` 可选，跨朝条可以晚建。一朝之内的上下级查朝代条；问「某地历代叫什么、归哪里」查跨朝条。

| 字段（两层相关） | 类型 | 必填 | 含义 | 取值 |
|---|---|---|---|---|
| `place_level` | string | 可选（缺省 `concept`）；新建朝代条**必写** | 层级 | `concept`｜`concrete`（P12） |
| `dynasty_ids` | array<string> | 条件：朝代条**必填**；跨朝条不得有 | 本条所属朝代 | dynasty id；唐含武周、元含蒙古时一并挂（P13） |
| `concept_id` | string | 可选；只许朝代条 | 所属跨朝条 | place 跨朝条 id（P14） |

例（朝代条，平陸縣（明），节录）：

```json
{
  "subtype": "place",
  "place_level": "concrete",
  "primary_name": "平陸縣",
  "dynasty_ids": ["hixi1ubjrxfw"],
  "concept_id": "<跨朝条 平陸縣>",
  "history": [
    {
      "start": 1368,
      "end": 1644,
      "dynasty_ids": ["hixi1ubjrxfw"],
      "name": "平陸縣",
      "level": "縣",
      "parent_id": "<朝代条 解州（明）>",
      "note": "《明史》卷四十一〈地理志二〉：平陸，州東南。…"
    }
  ]
}
```

## 区域条（place_level=region）

两淮、中原、西域、河東、遼東、嶺南等**区域泛称**不是某一级政区，常被总目反复提到（2026-10-30 用户定建条）。第三层，与跨朝条、朝代条并列：

- `place_level: "region"`；**不得有** `dynasty_ids`、`concept_id`（P13、P14）；`history` 可省（有则照常校验）；**不进政区层级**——政区条的 `parent_id` 不得指区域条（P14 上级同层）。
- 必写 `primary_name`；异写、简称、旧称入 `alt_names`（`異寫`／`簡稱`／`舊稱`），大范围说明与今地约当写 `description.text`（自写，不抄 CBDB／CHGIS），`modern` 可选。
- 同形问题：与县府同名者（河東、淮南）区域条与政区条并存，build 的 place_keys 候选带 `place_level: "region"`，**不标 default**，由上下文挑。
- 古国名（燕、秦、楚）属朝代专名，不在此层。

## 跨朝条（一地一条＋沿革）

一地一条＋沿革；上级写在下级的沿革项里。**现状（10-08）**：草稿库已建 921 条（overview#464 地名二期 P5a／P5b 批），正式库 0 条。沿革据公版地志原典人工核对，依据写在各沿革项 `note`；不采用 CBDB／CHGIS 的内容或编号。

| 字段 | 类型 | 必填 | 性质 | 含义 | 取值 | 谁写 | 例 |
|---|---|---|---|---|---|---|---|
| `primary_name` | string | **必填** | 原生 | 地名 | 非空（P01） | 录入 | `"開封府"` |
| `history` | array<object> | **必填**（非空） | 原生 | 沿革 | 各项时段不重叠（可有空档）（P01、P02） | 录入 | |
| `history[].start` | integer | 可选 | 原生 | 本段起年 | 整数公历年，`start ≤ end`（P02） | 录入 | `960` |
| `history[].end` | integer | 可选 | 原生 | 本段止年 | 整数，≤ 1912（其后用 `modern` 表达）（P02） | 录入 | `1053` |
| `history[].dynasty_ids` | array<string> | 可选 | 原生 | 本段所属朝代 | dynasty id，须存在（P04）；本段年份须为所挂各朝代起讫的并集覆盖（端点相接算覆盖；朝代缺起讫者不查），否则 WARN——元明、明清之际等交替年份要补挂前朝或拆段（P11） | 录入 | `["hixi1ubk35zj"]` |
| `history[].name` | string | **必填** | 原生 | 本段当时之名 | 非空（P01） | 录入 | `"汴州"` |
| `history[].level` | string | **必填** | 原生 | 政区层级（山川条为自然地理类别） | 14 值：`國`｜`郡`｜`州`｜`府`｜`軍`｜`監`｜`路`｜`道`｜`省`｜`縣`｜`廳`｜`都`｜`山`｜`水`（P01）；`山`、`水` 只用于山川条（山、岭、河、江、湖、海），见下〈山川条〉。草稿库 10-08 用到：`縣` 2,776、`州` 1,726、`府` 472、`路` 318、`軍` 112、`郡` 85、`省` 68、`道` 16、`監` 8、`都` 7、`廳` 2 | 录入 | `"府"` |
| `history[].parent_id` | string | 可选 | 原生 | 本段上级 | place id，须存在、不自引、无环（P03）；上级在本段年份内须有沿革段覆盖（端点相接算覆盖），否则 WARN，应在空档处拆段、该段上级留空（P10） | 录入 | `"1jb8kox0psbuo"` |
| `history[].note` | string | 可选 | 原生 | 本段依据 | 自由文本（草稿库 5,590 项全有） | 录入 | `"《宋史》卷八十五〈地理志一〉：…"` |
| `modern` | object | 可选 | 原生 | 今地对照 | `{text, adcode?, relation, note?}`（P06） | 录入 | `{"text":"河南省開封市（府治在今老城區）","adcode":"410200","relation":"治所今在"}` |
| `modern.text` | string | 条件：有 `modern` 时必填 | 原生 | 今地 | 自由文本 | 录入 | `"河南省洛陽市"` |
| `modern.adcode` | string | 可选 | 原生 | 行政区划代码 | GB/T 2260 六位数字（P06）；草稿库 808／921 | 录入 | `"410300"` |
| `modern.relation` | string | 条件：有 `modern` 时**必填** | 原生 | 古今关系 | 5 值：`同名同地`｜`治所今在`｜`轄域約當`｜`沿用其名而異地`｜`無對應`（P06）。草稿库 10-08：`治所今在` 468、`同名同地` 322、`轄域約當` 127、`沿用其名而異地` 3、`無對應` 1 | 录入 | `"治所今在"` |
| `modern.note` | string | 可选 | 原生 | 说明 | 自由文本 | 录入 | |
| `predecessors` | array<object> | 可选 | 原生 | 前身 | 每项 `{id, kind, year?, note?}`，`id` 须为 place（P07）；写在后继一侧；草稿库现无 | 录入 | |
| `predecessors[].kind` | string | **必填** | 原生 | 承继方式 | 3 值：`析出`｜`並入`｜`改置`（同一地朝内改名或升降，朝代条用）（P07） | 录入 | |
| `predecessors[].year` | integer | 可选 | 原生 | 承继发生年 | 整数公历年 | 录入 | |
| `predecessors[].note` | string | 可选 | 原生 | 说明 | 自由文本 | 录入 | |
| `coords` | object | 可选 | 原生 | 坐标（2026-12-06 起放行，原 P08 禁令解除） | `{lat, lon, precision, basis, source, note?}`，见下〈坐标〉；`lat` 0–60、`lon` 60–150（P08） | 录入 | `{"lat":34.79,"lon":114.35,"precision":"治所","basis":"今治所","source":"Wikidata Q… （CC0）"}` |

- 同名异地出 INFO 清单；同名且上级链相同的疑重复 WARN（P09）。朝代条只与同名同朝代的朝代条比，跨朝条与朝代条不互比。
- `_children`（沿革项 `parent_id` 反查）、`_span`（各段起讫的总跨度）、`_concretes`（朝代条 `concept_id` 反查，只在跨朝条上）由 build 派生。
- `place_keys.json` 候选里朝代条带 `place_level: "concrete"` 与 `dynasties`，按朝代挑；`default` 只在跨朝条间标，某键只有一条跨朝条、其余都是朝代条时标那条跨朝条。
- 草稿库 place 的 `history[].dynasty_ids` 已直接指正式库 dynasty id（`hixi1…`），校验时加 `--ref-root <book-index>`（见[校验码](_checks.md)）。

例（草稿库，開封府 `1jb8lqn358dfk`，节录两段沿革）：

```json
{
  "schema_version": 1,
  "id": "1jb8lqn358dfk",
  "type": "entity",
  "subtype": "place",
  "primary_name": "開封府",
  "alt_names": [
    {
      "name": "汴州",
      "type": "舊稱"
    },
    {
      "name": "開封",
      "type": "簡稱",
      "ambiguous": true
    }
  ],
  "history": [
    {
      "start": 1053,
      "end": 1055,
      "dynasty_ids": [
        "hixi1ubk35zj"
      ],
      "name": "開封府",
      "level": "府",
      "parent_id": "1jb8kox0psbuo",
      "note": "《宋史》卷八十五〈地理志一〉：開封府，領縣十六（浚儀改祥符等）；皇祐五年（1053）曾置京畿路，至和二年（1055）罷，崇寧四年（1105）改開封府界為京畿路。五代（907–960）沿革志文未載，不寫。"
    },
    {
      "start": 1055,
      "end": 1105,
      "dynasty_ids": [
        "hixi1ubk35zj"
      ],
      "name": "開封府",
      "level": "府",
      "note": "…（本段年份上級條目無沿革段，上級留空。）"
    }
  ],
  "modern": {
    "text": "河南省開封市（府治在今老城區）",
    "adcode": "410200",
    "relation": "治所今在"
  }
}
```

## 山川条（2026-10-30 定）

山、岭、河、江、湖、海等自然地理实体建成跨朝条（`place_level` 缺省），不进政区层级：

- `history` 只写一段，`{"name": 同 primary_name, "level": "山" 或 "水"}`，不写 `start`／`end`、`dynasty_ids`、`parent_id`（山川无朝代，不挂上级）。`level` 取 `山`（山、岭、峰、岩）或 `水`（河、江、溪、湖、海）。
- `modern` 写今地（省市县级文字，`relation` 取 `同名同地`；古今名不同、故道已湮者在 `modern.note` 说明，`無對應` 用于古水已不存）；不写 `adcode`；山川坐标只许点（主峰、河源），线与面不做。
- 异写、古称、简称进 `alt_names`（`異體`｜`舊稱`｜`異稱`｜`簡稱`）；`ambiguous` 按〈ambiguous 规则〉（全库有 ≥2 条声称同名才标）。
- 与政区同名者（太湖縣、華山縣）分条，由匹配端按上下文取舍。
- 建档门槛：A33 库无地名中出现 ≥2 处；不对 CBDB、不存 `cbdb_*`。

## 古国古邑条与山川子类（2026-11-13 定，A11／A33／A42 已无异议）

**古国古邑**（齊、魯、楚、燕、蜀、衛、鄒、郢、鎬京等春秋战国以前的国、都、邑）建为**跨朝条**，与同名朝代条（秦、春秋齊）并存，靠上下文区分：

- `history` 一段 `{name, level: "國"｜"邑", start?, end?, dynasty_ids: [春秋／戰國等朝代], note}`；`level` 增 `邑`（古邑古城），古国用既有 `國`；不挂 `parent_id`。
- 可选 `polity_dynasty_id`（P16）：指同名朝代／政权条，只许跨朝条；古国条不标 `default`（匹配端按语境在国／朝代／县之间取舍）。
- `alt_names` 带「X國」等异写（`異寫`／`簡稱`）。

**山川子类**：可选 `geo_kind`（P15）∈ `山岳`（须 level=山）｜`河流`｜`湖澤`｜`海洋`｜`泉井`（须 level=水），只许跨朝条；存量山川条可暂无，逐步补。可选 `generic: true` 标单字泛称（河、江、淮、洛、湖），须同时有 `geo_kind`，不标 `default`。山川条 `history[].parent_id` 可选指所在州府跨朝条，**仅作消歧**（西山、南山、梁山），不改变山川不挂政区上级的原则。

## 建築条（寺观祠庙书院殿阁园林陵墓塔，2026-11-13 定，A11／A33／A42 无异议）

**处所类**地名：寺观、祠庙、书院、地名性或建筑性的殿阁（作处所的太極殿、文淵閣）、私家藏书楼、园林、陵墓、塔。建为**跨朝条**：

- `history` 一段 `{name, level: "建築", note?, parent_id?}`；`level` 增 `建築`，不挂 `start`／`end`、`dynasty_ids`（可不挂朝代）。`parent_id` 可指所在县（跨朝条）作同名消歧。
- 必写 `site_kind`（P17，封闭枚举）∈ `寺觀`｜`祠廟`｜`書院`｜`殿閣`｜`園林`｜`陵墓`｜`藏書樓`｜`塔`，只许跨朝条。`modern` 可选，`relation` 取 `同名同地`。
- 官署和館局（翰林院、武英殿修書處、內閣）仍归 office／collective，不进 place；「文淵閣大學士」这类殿阁加官职的整串不拆。
- 与政区同形者（竟陵、廣陵、晉陵等陵字县名）不是陵墓，不建此类。

## 坐标（2026-12-06 定；A11／GM3／Web 无异议；来源经用户定）

- `coords`：`{lat, lon, precision, basis, source, note?}`。`precision` ∈ `治所`｜`約略`｜`區域`；`basis` ∈ `今治所`（现行县治今址）｜`古籍方位`（总志里距方位推算）｜`人工`｜`CHGIS`（CHGIS V6 县级点）；`source` 必填，写「来源名＋许可简称」，如 `Wikidata Q… （CC0）`、`GeoNames （CC BY 4.0）`、`NGA GNS （公有領域）`、`TGN （ODC-By 1.0）`、`CHGIS V6 县级点 （CC0 1.0）`。**不得出自 CBDB**。
- 层级：朝代条放该朝治所，一朝内迁治的写进 `history[].coords` 分段；跨朝条放今治所或代表点。朝代条无坐标时 build 按其 `concept_id` 回落到跨朝条，派生 `_coords_inherited: true`，**只在 build 产物出现，不写进源档，不改 entity_id**。
- 传递规则：今治所坐标只给 `modern.relation` 为 `同名同地`／`治所今在` 的条（`precision: 治所`）；`轄域約當` 只给 `區域`；`沿用其名而異地`／`無對應` 不传（`basis: 今治所` 配这两种 relation 报 WARN）。
- CHGIS：只用「V6 县级时间序列点」数据集（Harvard Dataverse doi:10.7910/DVN/Q9VOF5），其页面声明 CC0 1.0，用户 12-06 定以页面声明为准（已与 CHGIS 负责人沟通）；府级点、面等其他数据集未含，使用前另核。证据截图在 A12 项目文件夹 `地名/证据/`。
- 展示：Web 以文字展示（`lat,lon·精度·依据·来源`），继承的标「沿用跨朝条」，暂不做地图。

## 校验码

| 码 | 适用 | 查什么 | 级别 |
|---|---|---|---|
| D3 | dynasty、reign、office、place | `dates` 键按 subtype 放行（office／place 有 `dates` 即错）；`start`／`end` 为整数、无 0 年、`start ≤ end`；dynasty 的 `period` 是现有 slug（ERROR）；有 `period` 而缺 `start`（WARN） | ERROR／WARN |
| P01 | place | `primary_name` 非空；`history` 为非空数组；各项为对象、`level` 在 16 值内、`name` 非空 | ERROR |
| P02 | place | 各项 `start`／`end` 为整数、`start ≤ end`、`end ≤ 1912`；各项时段不重叠 | ERROR |
| P03 | place | `history[].parent_id` 存在且为 place、不自引、上级链无环 | ERROR |
| P04 | place | `history[].dynasty_ids` 存在且为 dynasty | ERROR |
| P06 | place | `modern` 为对象、`relation` 必填且在 5 值内、`adcode` 为六位数字 | ERROR |
| P07 | place | `predecessors[].id` 存在且为 place、`kind` ∈ `析出`／`並入`／`改置` | ERROR |
| P08 | place | `coords`（及 `history[].coords`）形状：只许 lat／lon／precision／basis／source／note；`lat` 0–60、`lon` 60–150；`precision`、`basis` 在枚举内；`source` 非空且不含 CBDB（ERROR）；`basis=今治所` 而 `modern.relation` 为 沿用其名而異地／無對應（WARN） | ERROR／WARN |
| P09 | place | 同名异地组（INFO）；同名且上级链相同，疑重复（WARN） | INFO／WARN |
| P10 | place | 某沿革段写了 `parent_id`，上级在该段年份内须有沿革段覆盖（端点相接算覆盖），否则应在空档处拆段、上级留空 | WARN |
| P11 | place | 某沿革段的年份须为其 `dynasty_ids` 各朝代起讫的并集覆盖（端点相接算覆盖；朝代缺起讫者不查） | WARN |
| P12 | place | `place_level` ∈ `concept`／`concrete`（缺省 concept） | ERROR |
| P13 | place | 朝代条：顶层 `dynasty_ids` 非空且都是 dynasty；各段 `name` 同 `primary_name`、`level` 一致；段的 `dynasty_ids` 不出顶层所挂。跨朝条不得有顶层 `dynasty_ids` | ERROR |
| P14 | place | 上级同层：朝代条段的 `parent_id` 须指朝代条且朝代相交，跨朝条段的 `parent_id` 须指跨朝条；`concept_id` 只许朝代条、须指跨朝条 | ERROR |
| P15 | place | `geo_kind` 在 5 值内、只许跨朝条、各段 level 与之相配（山岳＝山，余＝水）；`generic` 只许 `true` 且须有 `geo_kind` | ERROR |
| P16 | place | `polity_dynasty_id` 须指 dynasty 条、只许跨朝条 | ERROR |

另适用全 Entity 通用码 E1、A1、O12（专名子类型）与 V01／V11／V15／V16，见 [校验码总表](_checks.md)。
