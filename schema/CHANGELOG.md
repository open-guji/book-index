# 格式变更记录

自 schema-v2（2026-10-07）起记。每条写：日期（洛杉矶）、改了什么、依据（issue／PR）。更早的沿革见 git 历史中的 `SCHEMA.md`。

---

## 2027-01-01　Work.subtype 新增 `modern_study`（现代研究著作）

- 今人研究著作只需在库里留记录供引用，不是古籍、不公开文本：`subtype=modern_study`，`period=modern`，不录 Book、不进四部分类；古籍统计一律剔除（build `stats.json` 的 `work`、`work_by_subtype` 不含它，另给 `modern_study` 计数）。
- 改动：`json/work.schema.json` 与 `db/schema.sql` 的枚举加值；work.md §一、§三补说明；build_derived.py `stats_product` 剔除。bim `mapping.py` 的 `work_subtype` 枚举同步。
- 首条数据：魏小虎《四庫全書總目彙訂》（整部一条）。依据：用户 2027-01-01 指示。

## 2026-12-06　place 放行 `coords`（解除 P08 禁令）

- place 可选 `coords`（及沿革段 `history[].coords`）：`{lat, lon, precision, basis, source, note?}`；`precision` ∈ 治所／約略／區域；`basis` ∈ 今治所／古籍方位／人工／CHGIS；`source` 必填，写「来源名＋许可简称」。`entity.schema.json` 加 `$defs/PlaceCoords`，非 place 子类仍不得有 `coords`（E1）；P08 由「出现即错」改为形状检查（范围、枚举、source 非空且不含 CBDB；`basis=今治所` 配 沿用其名而異地／無對應 报 WARN）。
- 来源限 Wikidata（CC0）、GeoNames（CC BY 4.0）、NGA GNS（公有领域）、TGN（ODC-By 1.0）、CHGIS V6 县级点（CC0 1.0）、古籍方位推算、人工；**不对 CBDB**。CHGIS 仅限 Harvard Dataverse「V6 Time Series County Points」（doi:10.7910/DVN/Q9VOF5），其页面声明 CC0 1.0，用户 12-06 定以页面声明为准（已与 CHGIS 负责人沟通）。
- `derived.md` 登记预留派生字段 `_coords_inherited`、`_people_by_place` 等（未实现，build 另 PR）。
- 依据：A12 方案（ai-team `domain/专名/规划/地名关联-schema草案-2026-12-06.md`），A11／GM3／Web 12-06 评审无异议；Web 要求坐标只以文字展示、不为地图预留结构。存量 0 条，本 PR 不写数据。

## 2026-12-06　people 新增 `places[]`（生卒葬居地）

- people 可选 `places[]`，每项 `{role, place_id, text?, year?, date_text?, basis?, sources[]}`；`role` ∈ 生／卒／葬／居／寓／祖籍；`sources` 用 `Citation`；只录库内已整理文本明载者，不取 CBDB 等外部库；籍贯仍用 `native_place_entity_id`；反向（某地生卒葬居了谁）由 build 派生，源档不存。
- 新检查 `.claude/qa/check_places.py`（L01–L05）；`entity.schema.json` 加 `$defs/PersonPlace`，非 people 子类不得有 `places`。校验码用 L 系列，避开 offices 的 F 系列。
- 依据：A12 方案（ai-team `domain/专名/规划/地名关联-schema草案-2026-12-06.md`），A11／GM3／Web 12-06 评审无异议（A11 建议单开 L 码）。存量 0 条，本 PR 不写数据；`_people_by_place` 等派生字段另 PR。


## 2026-12-06　地名关联：Book `publication_info.place_id`、Work `subject_place_ids`（纯增量）

- Book `publication_info` 加可选 `place_id`（刊刻地的 place 条，朝代条优先；`place` 文本照留）；Work 加可选 `subject_place_ids`（所志之地，暂只方志；`region` 照留）。Work、Collection 的 `publication_info` 不加 `place_id`。
- 校验：B-P01（`place_id` 须指存在的 place，ERROR）、B-P02（指向墓碑，WARN，改指 `merged_into`）、W-P01（`subject_place_ids` 每项存在且为 place、无重复，ERROR；墓碑 WARN）。place 条合并时 `entity_merge.py` 同步改指这两处。
- 目录库：bim `mapping.py` 加 `book.pub_place_id`、`work.subject_place_ids`（text[]）两列。
- 数据由 A11 按 A12 的映射表（只取置信度「高」）写入；见 A12 草案 ai-team `domain/专名/规划/地名关联-schema草案-2026-12-06.md`。

## 2026-12-01　`loss_status` 判准简化；辑本→原书用 `derived_from`

- `loss_status` 三档：`extant` 传世、`partially_extant` 部分流传（传本不全，或传本已无而别书有引用，不管有没有辑本）、`lost` 全佚（几乎没有直接引用）。不再由辑佚档之有无推导，辑佚档不再写 `loss_status`。
- 辑本立独立 Work，存佚按自己判；与原书的关系用 `related_works` 的 `derived_from`（辑本→原书，单向，只写辑本一侧）。不加字段、不新增关系词。
- 同日另有 PR 给仅见于史志著录的 Work 批量标 `lost`（依据写入 `loss_status_evidence.basis`）。
- 依据：用户 2026-11-30 定；调研见 ai-team `domain/目录与资源/设计/2026-11-佚书与辑佚书建模调研计划.md`。

## 2026-11-30　非书籍载体：Book 加 `carrier`、`external_ids` 增键；Work `subtype` 加 `inscription`／`document`

- 录入金石、甲骨、简帛、碑刻、墨迹等（用户 11-30 定）：不新增记录类型，文本是 Work、实物是 Book、批次是 Collection。方案见 ai-team `domain/目录与资源/设计/2026-11-金石简帛等非书籍载体录入调研与计划.md`。
- Book 新增可选 `carrier`（载体类，8 值闭集：原石／原器／甲骨／簡牘／帛書／墨跡／磚瓦陶／其他；书册不写；拓片仍用 `edition_type=拓本`）。
- Book `external_ids` 在 `zhsy_id` 之外增 7 键：`jicheng`、`mingtu`、`heji`、`npm`、`kyoto_takuhon`、`ihp_rub`、`nlc_rubbing`（著录号、馆藏号，字符串）。
- Work `subtype` 加 `inscription`（铭刻）、`document`（文书）；成篇的碑志文仍用 `article`。
- 纯增量，存量数据不动。目录库：bim `mapping.py` 加枚举 `book_carrier`、列 `book.carrier` 与 `ext_*` 七列，`schema/db/schema.sql` 重新生成；界面 Book 页显示载体与著录号，人物页把两种新细类归入单篇。

## 2026-12-06　`stats.json` 加 `facsimile`、`holding`（纯增量，契约号不变）

- 首页进度数字：`facsimile`＝有影印（resources 含 image）的存活 Book 数；`holding`＝存活 Book 的 provenance 项总数。

## 2026-11-19　build 加 `_build/stats.json`（契约 7）

- 首页总数要「存活」记录数：`index/` 与网站 `meta.json` 照列 `merged_into` 墓碑（Work 含墓碑 91 万余），不宜直接当总数。build 新出 `stats.json`：`{work, work_by_subtype, book, collection, entity}`，只数本仓非墓碑记录，`work_by_subtype` 缺 subtype 记入 `book`。
- `CONTRACT` 6→7（纯增量）。依据：A41 请求（GUJI-755）。`build/contract-sample/` 待下次全量重生时带上（`make_contract_sample.py` 已加拷贝）。

## 2026-11-16　Work 加可选字段 `region`（方志地区）

- 动机：方志同名跨省极多（康熙清河縣志在河北邢台与江苏淮阴各一部），库内 Work 无地区信息，无法与《中國地方志總目提要》(1996) 配对。
- `schema/json/work.schema.json` 加 optional string `region`（非空），层级以 `/` 分隔，照录总目 1996 的省／地区节点；`schema/work.md` 字段表同步；bim `db/mapping.py` 给它一列 `work.region`，`schema/db/schema.sql` 同步。
- 数据：用 `indexed_by[source=中國地方志總目提要].section` 回填已挂 1996 条目的方志 Work（迁移性质，不改 revision／revised_at）。Book／Entity／Collection 不受影响。

## 2026-11-15　`related_works` 的 `collected_in` 可带 `volume_index`／`order`；build 加 `_contents` 与 `contents/` 分页
- 单篇诗文挂所在总集／别集（用户 11-15 定「方案 A」，不另建篇目 Collection）：沿用 `collected_in`，项上可带卷次 `volume_index`（形同 contained_in）与卷内次序 `order`；别的关系词不得带（JSON schema if/then 拦）。
- build：被 `collected_in` 指向的 Work 出 `_contents {total, pages}`，篇目在 `contents/<id>/<n>.json`（Work 卡＋`vol`／`ord`，按卷次、次序排，每页 200）；Work 卡片（`_works`、`_related`、`_members` 等处）加 `st`（subtype，book 与缺省不写），供人物页分开「著作」与「单篇」；`CONTRACT` 5→6（纯增量）。
- 目录库：bim `work_relation` 加 `volume_index`、`orig_order`（bim#357）。

## 2026-11-14　Work `subtype` 加 `ci`／`qu`／`fu`，新增 `incipit`（首句）
- 单篇诗文收录（用户 11-14 定）：单篇分五类 `poem` 诗、`ci` 词、`qu` 散曲、`fu` 赋（含騷）、`article` 文，不再分下一层；新增可选 `incipit` 记首句，与题名、首位作者一起作去重键。方案见 ai-team `domain/目录与资源/设计/2026-11-单篇诗文收录方案.md`。
- 存量改类 203 条：题名为赋、楚辭篇章（九歌、九章、離騷、招魂、九辯等）的 article 110 条改 `fu`；題名以「詩」「歌」结尾（不含序、記、啟等）的 article 89 条改 `poem`；敦煌「曲子」4 条改 `ci`。
- 目录库：bim `mapping.py` 枚举与 `work.incipit` 列（bim#356）；`schema/db/schema.sql` 重新生成。

## 2026-11-13　地名顶层键 `geo_kind`／`generic`／`polity_dynasty_id`／`site_kind` 补进 JSON schema
- 四键 place.md 与 P15–P17 检查早已写定，数据里也有（geo_kind 4,560 条、generic 38、polity_dynasty_id 28），但 `entity.schema.json` 没列，check_schema 报 unknown-field。现补 properties：`geo_kind` ∈ 山岳／河流／湖澤／海洋／泉井；`generic` 只许 true；`polity_dynasty_id` 为 Id；`site_kind` ∈ 寺觀／祠廟／書院／殿閣／園林／陵墓／藏書樓／塔。只许 place，其余子类禁用。
- 目录库：bim `mapping.py` 在 `place` 表加四列，`polity_dynasty_id` 加悬空检查与外键（bim#351）；`schema/db/*.sql` 重新生成。
- 依据：A12 请求（#2404 只补了 level 枚举）。office_scope（#2446）同批进目录库映射（bim）。

## 2026-11-13　office 加 `office_scope`（现只有「地方官」）、校验码 O13
- 官职口径 C（用户 11-13 定）：知縣、知府、知州、巡撫、總督、布政使、按察使等地方官不挂官署，在具体条标 `office_scope: "地方官"`，所属政区由人物 `offices[].place_id` 表达，不加 `place_ref`。`office_class` 是官类（職事官／差遣…），知縣本身就是職事官，所以另开字段，不往 15 值里塞。
- 字段可选，只许具体条；概念条与官署条不得有（同 `office_class` 的禁用表）；取值走 `entity_subtypes.OFFICE_SCOPES`，将来加京官、武职等只改这张表和 JSON schema 枚举。O13：值不在枚举 ERROR；`地方官` 条仍有 `institution_ref` WARN。
- 同改：`entity.schema.json`（properties 加 `office_scope`，各子类型禁用表同步）、`entity_subtypes.py`、`check_v2.py`、`build/names.py`（office_keys 候选带 `office_scope`，A33 抽取器读它）、`office.md`、`_checks.md`。bim `mapping.py` 的映射由 A11 补（A11 已同意）。
- A11、A33、A42 均无异议（A42 检索暂不用）。

## 2026-11-13　place 加「建築」条（寺观祠庙书院殿阁园林陵墓塔）：`history[].level` 增「建築」、`site_kind`、校验码 P17
- 处所类地名建为跨朝条：`history` 一段 `{name, level:"建築"}`，可不挂朝代；`parent_id` 可指所在县消歧；`site_kind`（封闭枚举：寺觀／祠廟／書院／殿閣／園林／陵墓／藏書樓／塔）必写，只许跨朝条。官署館局仍归 office。
- JSON schema 只补 `level` 枚举的「邑」「建築」；`geo_kind`／`generic`／`polity_dynasty_id`／`site_kind` 四个顶层键尚未进 JSON schema（进了会触发 schema-landed 的目录库映射覆盖闸，需 A11 先在 book-index-manager 的 mapping.py 加映射），已通知 A11。build 的 place_keys 候选带 `site_kind`。
- A11、A33、A42 均无异议；依据：A33 b27 殿本地名剩余清单寺观 390 键（殿阁口径方案 A）。

## 2026-11-13　人物 `offices[].kind` 加枚举值「檢校」
- 枚举由 兼／權／試／判／守／行／知／充 增为 …／檢校。唐宋以後史书常见「檢校X」带衔；库有专条（檢校太師等）仍挂专条，没有就挂基官并写 `kind:"檢校"`、`text` 保留原文。
- 只新增枚举值，旧数据不变；`check_offices.py`（F03）与 schema 文档同步。A11、A33 无异议（A33 抽取器不抽 kind），A42 已通知。
- 依据：A12 P1d 唐代任官重跑（#2378）。

## 2026-11-13　人物 index 的 `office_ids`／`office_place_ids` 不收 `kind: 檢校`
- 檢校官是加銜、不是實任，搜索过滤不收（A42 要求）；`_holders`／`_officials` 反查照列，卡片带 `kind`。库里若有「檢校X」专条，以其 office_id 写成普通项的照常计入。

## 2026-11-12　人物 index 加 `office_ids`／`office_place_ids`（搜索过滤）
- people 的 index 分片条目加 `office_ids`（所任官职，解到存活条并沿 `concept_id` 展开跨朝上位条，按「知州」能查到各朝）、`office_place_ids`（只取 `offices[].place_id`）；都去重排序，不含赠官、不就，口径同 `_holders`。没有任官的人不写这两个键。
- 只有 build（`build_derived.py`）才出：要解并条、展开上位官职，单条记录做不到，所以 bim `entry_extractor` 与 ui `storage.ts` 不跟（同 `has_collated` 先例）。
- 实测：3,638 人有 `office_ids`，953 人有 `office_place_ids`。用途：A42 的 Meili filter，不进全文召回。

## 2026-11-12　build 派生任官反查 `_holders`／`_officials`
- office 条产物加 `_holders`（历任者），place 条加 `_officials`（在此地任官者），都由 people `offices[]` 反查，不含 `posthumous`、`declined` 的项。卡片为新 `$defs/TenureCard`：人物卡（id、name、dyn；枢纽只有 id＋h）加该项的 `text`、`kind`、`start`、`end`，`_holders` 带 `place`、`_officials` 带 `office`（各 `{id,name}`）。按任职年排、无年份的殿后，每条至多 300 张，总数在 `_holders_total`／`_officials_total`。
- 源档不写这些键。代码在 `build/names.py`，从文件、从库（`--from-db`）两条路同出。
- 实测（book-index main，宋史任官全量后）：1,132 个官职有 `_holders`（最多 知州 286 项，条目 29 KB），523 个地名有 `_officials`（最多 兩浙路 24 项）；1,655 个条目按 derived-entry schema 校验 0 错。
- 依据：用户 11-12 定「先做反查数据」；A12 任官统一方案 §四。

## 2026-11-12　people 新增 `offices[]`（任官记录）
- people 可选 `offices[]`，每项 `{office_id, text, kind?, posthumous?, declined?, place_id?, institution_id?, start?, end?, date_text?, basis?, sources[]}`，`sources` 用 `Citation`；只录古籍传记明文，按传文先后排列；反向（历任者）由 build 派生，源档不存。`kind` 只记任命方式（兼／權／試／判／守／行／知／充），赠官追封用 `posthumous:true`，未就用 `declined:true`。
- 新检查 `.claude/qa/check_offices.py`（F01–F07）；`entity.schema.json` 加 `$defs/PersonOffice`，非 people 子类不得有 `offices`（官署的 `offices` 反向列表本就禁写，I11 不变）。
- 依据：A12 方案与 A11／A33／A42 评审（ai-team `domain/专名/规划/任官关系-统一方案-2026-11-12.md`）。目录库 `person_office` 两表与 bim 映射由 A11 先合。存量 0 条，本 PR 不写数据。

## 2026-11-12　Entity 墓碑许写 `merged_basis`（L0 收口）
- `entity.schema.json` 墓碑桩 `maxProperties` 8→9：`entity.md`〈并条与退役〉本就规定被并方写 `merged_into`、`merged_basis`，第 8 组（#2215）定上限时漏算 `merged_basis`，致 11-08 起 Entity 并条（#2250、#2255、#2256）的墓碑全库校验报错。
- 顺手清 11-08 新建条带回的旧账：`review` 占位 641 条（#2252，11-05 已定删）、`qualifier.target: null` 23 条（#2251／#2270，改为省略）。全库 Entity `check_schema` ERROR 670→0。

## 2026-11-05　删 `review` 占位与全库 0 条的字段（目录库 v2 设计，用户定）
- 删 `review`：Entity 121,416 条、Work 49 条，全是 `{"status":"unreviewed"}`，没有一条审过；连同 `common.schema.json` 的 `$defs/Review`。Book／Collection 早已删（第 8 组）。`verify.py` 改为见到 `review` 即报残留。网站卡底 `CardFoot` 本就不显示「未審核」，无可见变化。
- 从 schema 删全库 0 条的字段：Work `preferred_book`；Book `provenance[].seal_marks[]` 的 `position`、`source`（连同 B-S05 校验）；`PublicationInfo.source`；`JuanCount.unit`、`source`（`juan_count` 只剩 Collection 14 条）；`Source.position`；官署 `superiors[].end`；Book `publication_info.source`；Collection `related_books`；地名 `history[].parent_text`（连同 P03 的并存 WARN）；出版者 `owners[].start`、`end`。
- 数据文件原样保留缩进与结尾换行，只删这一个键。`schema/db/` 的表结构随目录库 v2 一起改，不在这次。

## 2026-11-04　不再统计「缺依据」（可做可不做第 13 组，用户定）
- `period_basis`／`dynasty_basis` 改为可选：只在值是判断出来的时候写（几说取一、推测、与常规推法相异），能从现有字段推出的不写。删 Work schema 的两条 if/then 必填与 `check_schema` 的 `period-no-basis`／`dynasty-no-basis` WARN（Entity 21,300／12,088 条）。存量不补、不删。
- `indexed_by`／`emendated_by` 的 `title_info`、`summary` 改「有就写」，删 `index-entry-missing` WARN（约 450 条，原目录本无）。
- Book 的 `indexed_by[].summary` 可写该版本自己的著录（如《中國通俗小說書目》逐版本条，104 条）；照抄 Work 同目录解题的 6 条删掉。删 `book-index-summary` WARN。
- 人物 `description.sources` 为空（230 条）不统计。
- 全库 `check_schema`：ERROR 0，WARN 由 33,950 降到 0。

## 2026-11-04　Book 的 `attached_texts` 并入 `additional_titles`（第 12 组；S2-T）

- `Book.additional_titles` 的项：字符串＝异名；对象 `{book_title, type:"附刻"}`＝附刻之书。`Book.attached_texts` 删除（303 本已迁，25 本两者并存均保留）。
- `index/` 条目不变：仍分别出 `additional_titles`（异名）与 `attached_texts`（附刻），迁移前后 1197 本逐字相同。
- 读者：build（`_titles_split`）、bim（`split_extra_titles`／`splitExtraTitles`）已同口径；网站 item-seo 的 Book JSON-LD `alternateName` 需滤掉 `type:"附刻"`（A41）。
- 脚本 `scripts/book_attached_texts.py`，回滚原值 `.claude/qa/attached-texts-rollback.tsv`。

## 2026-11-04　office／官署的 parent_id 改名 concept_id（可做可不做第 12 组②，用户定）

- office 具体条、官署(collective) 具体条的顶层 `parent_id`（指所属概念条）改名 `concept_id`，与 place 朝代条的 `concept_id`（指跨朝条）同名同义：具体→概念。dynasty、publisher 的 `parent_id` 是真上下级，place 沿革 `history[].parent_id` 是行政上级，都不动。
- 存量：正式库 office 1,042、官署 114 个文件，原位改名（键序不变）；脚本 `.claude/qa/schema-review/rename_office_parent_to_concept.py`（幂等）。草稿库无存量。
- schema：`concept_id` 说明泛化；office、官署条不得再写 `parent_id`；概念条（及合称条）不得有 `concept_id`；people／reign／seal／dynasty／publisher／非官署 collective 不得有 `concept_id`。
- 校验 O04／I03／O11／I07 改读 `concept_id`；build `names.py` 的 `_children` 反查改读它。
- **派生契约不变**：`office_keys` 候选键名仍叫 `parent_id`（值取自 `concept_id`），`_children` 形状不变，`CONTRACT` 不升。读者：仅 build；网站、bim UI 不读该字段（已核）。

## 2026-11-04　Work 存佚证据并成 `loss_status_evidence`（第 12 组；S1）

- Work 的 `loss_status_basis`（判定依据）与 `loss_status_note`（说明）并成一个对象 `loss_status_evidence: {basis?, note?}`（至少一项），旧两键删除；迁移 3,477 档，文字原样搬入。
- 读者核查：build、bim、网站均不读这两个键；仅 `schema/db`（schema.sql 的 `loss_status_basis`／`loss_status_note` 两列、`proto/roundtrip.py` 映射）需同步，由总控处理。
- 脚本 `scripts/migrate_loss_status_evidence.py`，回滚原值 `.claude/qa/loss-status-evidence-rollback.tsv`。

## 2026-11-04　people 的 cbdb_match／cbdb_source 挪出 external_ids（可做可不做第 12 组，用户定）

- `external_ids` 只留真标识（`cbdb_id`、`cbdb_id_alt`、`wikidata_id`、`viaf_id`）；匹配过程元数据挪到顶层 `external_ids_meta: {cbdb_match, cbdb_source}`，只许 people，紧跟 `external_ids`。
- 存量：正式库 35,270 个 people 文件。`external_ids` 搬空的删键。
- 同改：`entity.schema.json`、`entity_merge.py`（并条时元数据跟 cbdb_id 走）、字段文档、`schema/db`（`person` 加 `cbdb_match`／`cbdb_source` 两列，`entity_external_id` 不再有这两个 key）。
- 读者：仅 bim UI `EntityPage`（`cbdb_match==='auto'` 时显示「自动匹配」备注），另开 bim PR 两处都认；A12 的历史一次性脚本不改。

## 2026-11-04　资源整理收口（第 7 组 R2／R7；S3）

- 数据：删与站点登记（`schema/resource-sites.json`）相同的 `resources[].short_name`（Work 61,128 项、Book＋Collection 38,543 项；变体保留）；build 产物按登记补回 `short_name`，网站、搜索读产物，读法不变（A41 已确认）。
- 收紧：`single-member-group`、`short-name-redundant`、`group-undefined` 由 WARN 升 **ERROR**（全库存量均为 0）。写法：单资源用 `label`；`group` 只给真镜像（≥2 成员）并登记在 `resource_groups`；`short_name` 只在与登记不同时才写。
- 不做（待用户另定）：`resources[].id` 改名 `site`、`root_type: catalog` 与 `types:["catalog"]` 合并、`volumes` 形状统一。

## 2026-11-03　Book `zhsy_id` 并入 `external_ids`（第 7 组 R3；S3；已通知网站）

- Book 新增可选对象 `external_ids`（目前只许 `zhsy_id`，与 Entity 的 `external_ids` 同名同义：外部编号），顶层 `zhsy_id` 删除；1,324 档的值原样搬入，键序其余不动。
- 读者核查：bim、网站、搜索、build 均不读 `zhsy_id`（网站 data-contract.mjs 字段表登记了类型，由 A41 自行移除）。

## 2026-11-03　Book 版本关系重设计（第 6 组；S2；#2212、#2216、#2219 与本步）

- **删**：`lineage.derived_from`、`lineage.related_to`、`lineage.category`、`dating.based_on`。`lineage` 只剩 `status`、`extant_juan`、`alias`、`note`。
- **`base_edition`**（所出之本，有向）项加 `relation`（怎么出来的）、`confidence`、`evidence`、`hypothetical_id`；`name` 改为三个 id 都没有时必填。带 `relation` 与 `book_id`／`hypothetical_id` 的项同时是版本图的边。
- **`related_books`** 项改为对象 `{book_id, relation?, confidence?, evidence?}`（不再收 id 字符串）；带 `relation` 的项是版本图的无向边；「同版」存副本一侧。
- **`dating.year_uncertain`**（布尔）新增，取代原 `lineage.year_uncertain`。
- `lineage.category` 并入 `edition_type`（词表内且原来为空的 125 本）；其余原文在 `ai_note`。`dating.based_on` 的 `relation` 并入底本项；无 `base_edition` 的 20 本合成底本名（7 个朝代栏误切的记作「底本未詳」）。
- 数据迁移 483 本，脚本 `scripts/book_version_relations.py`，回滚原值 `.claude/qa/version-relations-rollback.tsv`。派生产物名与形状不变（只新增边）。
- 读者：build（`derived_items`／`related_items`）、book-index-manager（Python `schema_fields`、UI `lineage-graph.ts` 等）。

## 2026-11-03　资源整理步 R0：`resources[].label` 与站点登记（第 7 组；S3；只放宽、加 WARN，不改数据）

- `Resource` 加可选 `label`；读者（book-index-ui）已兼容（bim #296）：带 `label` 而无 `group` 的资源按「只有一条的组」显示。
- 新增 `schema/resource-sites.json`：32 个常用站点代号→通用 `short_name`，覆盖现有 `short_name` 的 99.9%（99,672／99,725）。
- `check_schema` 新增 WARN：`single-member-group`（组里只有 1 条资源，应改写成 `label`；Work 55,252、Book 18,920）、`short-name-redundant`（与登记相同，不必写；约 9.9 万）。数据清完后升 ERROR。
- 方案与步骤见 `07-资源整理.md`（项目文件夹 总目/schema审查/）。

## 2026-11-03　删空或预留字段（第 8 组；S3）

- 从 JSON Schema 与文档删：Book／Collection 的 `todo`、`review`，Work 的 `todo`（全库 0 条）；Book 的 `zhsy_retrieved_at`、`authors[].cbdb_retrieved_at`（0 条）；Book `appendix`（仅《新鐫全部繡像紅樓夢程甲本》1 条，原文并入该条 `ai_note` 末尾，原档存 `.claude/qa/schema-s3-group8-1103/BEFORE-*`）。Work `review`（49 条）与 Entity `todo`／`review` 存量不动。
- Entity `retired`／`retired_reason`：5 条坏名／同名分裂退役条（賀瑒、王儉、廋信、費沉、沉重）名下已无作品、全库无引用，**删档**（原档存 `.claude/qa/schema-s3-group8-1103/`，可回滚），并从 schema 与文档去掉这两个字段。
- 此后再写这些键会报 unknown-field。

## 2026-11-03　office／官署顶层 `basis` 改名 `function_basis`（可做可不做第 9 组，用户定）

- 异义同名：office、官署顶层 `basis` 是职掌（`function`）的依据，与 `dates.basis`（年值依据）、`rank.basis`（品秩依据）同名。改名 `function_basis`，其余同义异名只进字段词典，不改数据。
- 存量：正式库 2,641 个文件（office 1,999、官署 642），纯改键名，值不动。
- 同改：`entity.schema.json`、`entity_subtypes.py`（O02／I02 及 seal／publisher 禁字段表）、office.md／collective.md／_checks.md、`schema/db` 的列名与 roundtrip 映射。
- 读者核查：bim、网站（kaiyuanguji-web）、build 均不读此键。

## 2026-11-03　删并条历史字段，并条账只留在墓碑与台账（可做可不做第 5 组，用户定）

- 四类记录删 `merged_in`、`merged_from`、`merge_history`，`indexed_by[]` 删 `merged_from`（x-legacy keep 分支一并去掉）；`MergedIn`／`MergedFrom`／`MergedInItem`（common）与 `MergeHistoryItem`／`EntityMergedInItem`（entity）定义删除。此后再写报 unknown-field（ERROR）。网站、搜索只读 `merged_into`，不受影响。
- 存量：正式库 31,903 个文件、58,785 项（Work merged_in 25,984、merged_from 18,417、indexed_by.merged_from 595、merge_history 178；Book merged_from 7,396；Collection merged_from 12；Entity merged_in 1,981、merge_history 4,222），草稿库 Book merged_from 915 个文件 1,141 项。删前逐项导出到 `.claude/qa/purge-tombstones/ledger/history-20261103.tsv`、`history-draft-20261103.tsv`（脚本 `.claude/qa/merge-history/strip.py`）。
- 墓碑照留（过渡，定期清）。`merged_basis`（原只在 Work、草稿库墓碑上）改为四类墓碑通用：`{rule, at, by, why}`（定义移到 `common.schema.json#/$defs/MergedBasis`，草稿库旧键 `author_as_written`、`indexed_by` 仍认）。`mergework.py` 改为被并者写墓碑（原来删档、在 keeper 写 `merged_in`），`entity_merge.py` 改写 `merged_basis`；两者都把原指被并者的墓碑改指 keeper。`purge.py` 清墓碑时把 `merged_basis` 写进台账。
- 读者同步：`verify.py` 去掉「被併旧 id 無墓碑」一项（消失的 id 只认台账）；`dedup-census.py` 去掉 H 类；`check-duplicate-audit.py`、`audit-merge-ledger.py` 不再要求 keeper 记历史；`backrefs.py` 去掉 `--unexecuted`；bim `promotion.py` 的 E07 并条证据改读台账。

## 2026-11-03　共用对象收紧：IndexEntry 去掉旧分支 `ai_note`（S3 阶段 4；不改数据）

- `indexed_by[]`／`emendated_by[]` 里的 `ai_note`（原 x-legacy WARN）全库实测 0 条，删该分支；此后再写会报 unknown-field（ERROR）。
- Book 的 `indexed_by[].summary` 不再要求（#2190 已删尽 Book 层 summary），Book 上再出现 summary 报 WARN `book-index-summary`；Work 照旧必填。
- 其余 WARN 仍有存量，**不能升 ERROR**：`index-entry-missing`（Work 436）、`period-no-basis` Entity 21,300、`dynasty-no-basis` Entity 12,090＋Work 5,347、`group-undefined` Work 690＋Book 65、Entity `alt_names[].type` 旧写法 53。`legacy-keep` 的 INFO 项按 legacy.md 长期保留。

## 2026-11-03　删除 `updated_at`（S3-A6；四类记录 schema 与 common 同删）

- 无写入方、无读者的时间戳：Book 19,358、Work 72,430、Collection 57、Entity 68,158 条存量已由各家数据批改删尽（#2192／#2193／#2194），本次从 `common.md §八`、四个记录 schema、文档里去掉该键；`revision`／`revised_at` 不动。
- 此后记录再带 `updated_at` 会报 unknown-field。`DateTime` 定义保留（promotions.schema.json 仍引用）。

## 2026-11-04　叢編原序第 2、3 步：数据迁完，build 只认 `order`（S5-O）

- 68 条 Work 的 `details: "叢編原序 N"` 已迁为 `order: N`（#2230）；build 删除对旧 `details` 正则的回退（本步），旧写法此后不再被读。派生 `ord` 值不变。

## 2026-11-04　`contained_in[].order`（叢編原序）成为正式字段（S5-O；第 1 步：放宽＋两认）

- Work、Book 的 `contained_in[]` 项新增 `order`（整数 ≥1），取代 `details: "叢編原序 N"`。build 优先读 `order`，没有再回退旧正则（过渡期两认）；派生输出的 `ord` 不变，网站、搜索、bim ui 不用改。
- 数据迁移（68 条 Work，全是 `details` 恰为「叢編原序 N」）与收紧（build 删回退、文档删旧写法）另两步，各自 PR。DB 草案 `member_of.orig_order` 与 `order` 对映。

## 2026-11-03　Book 删 `_siblings*`，契约升 4（S5-H/I/N；A41 已核无页面读）

- Book entry 删除 `_siblings`／`_siblings_more`／`_siblings_total`（261.6 万张重复卡片，约占 Book entry 的 30.8%）；同版本列表读 Work 的 `_books`（I：`_books` 成为同版本卡片的唯一一份）。
- `CONTRACT` 3→4（非增量改动）。`_edition_count` 保留（A42 的 indexer 只读它，另有 95% 覆盖闸）。
- 网站 `ops/data-contract.mjs` 与测试夹具由 A41 在合并后跟进。

## 2026-11-03　仓内不再提交 `index/`（S5-D；产物删除，读者读 build 产物）

- 删除 `index/works|books|entities|collections.json` 与印章表 `index/seals.json`、`index/seals/`；`index/` 只作为 build 产物（`<out>/index/`、COS）存在。`index.schema.json` 的形状不变。
- `build_derived.py`：`--write-index` 已废（不再写仓内）；报告去掉 `drift_vs_repo_index`；`verify.py` 的 index 条目改由记录经 `index_entry` 现算，不再比对仓内印章表。
- bim `GithubStorage`（读源仓 `index/`）标为废弃（book-index-manager#288）。
- `schema/entity/*.md`〈真实示例〉去掉「index」列，`tests/test_entity_examples.py` 同步。

## 2026-11-03　补登派生字段 `_concretes` 与 place 卡 `dynasties`（S5-A；不改数据、不改代码）

- build 已在产出、但文档与 schema 一直没有的两处纯增量：place 跨朝条的 `_concretes`（朝代条按 `concept_id` 反查，实测 10,819 条 entity）；place 卡（`_children`／`_concretes` 的元素）的 `dynasties`（朝代名数组）。
- `derived.md〈四·4.5〉〈五·5.9〉〈十一〉` 与 `derived-entry.schema.json`（`PlaceCard.dynasties`、place 子类型的 `_concretes`、顶层 `_` 白名单）同步；契约样例加一条跨朝条。`check_schema --build` 因此不再对这两处报 ERROR（此前约 4.6 万条）。
- `CONTRACT` 保持 3：升版要改 `build_derived.py`，该文件本轮归 S2，另行排期。

## 2026-11-01　people 加可选字段 `relations[]`（亲属师承关系；A12，已通知 A11／A33／A42）

- `entity.schema.json` 加 `relations`（项 `PersonRelation`：`type` 12 值枚举、`entity_id`、`basis`、`sources[]`），非 people 子类型一律禁用；`people.md`、`_common.md` 同步。
- 双向对称写入，只连双方都唯一确定者；依据只来自库内已整理的文本（四庫提要等著录、正史列传），`sources` 必填并指到具体文本；不从 CBDB 导入。
- 不改既有字段；build 暂不派生，网站暂不显示。

## 2026-11-01　并条墓碑改为定期整体清理（用户定；不改字段）

- 墓碑（`merged_into`）从「永久不删」改成过渡状态：并条后先留墓碑，稳定后用 `.claude/qa/purge-tombstones/purge.py` 整体删。首批清掉 28,733 个（Work 20,854、Book 6,068、Entity 1,799、Collection 12）。
- 保留不删的：book-text 全文还挂在墓碑 id 下的（460）、墓碑上带的著录或资源未并入留存条的（32）。
- 旧 id → 终点对照留在 `.claude/qa/purge-tombstones/ledger/`；`verify.py` 不再要求被併 id 有墓碑，改为「消失的 id 须在并条账或台账里有记录」。
- 说明见 `common.md〈并条账〉`。

## 2026-10-25　Collection 加 `merged_into`／`merged_from`（墓碑；去重方案部分 6，用户 10-25 放行）

- `collection.schema.json` 加 `merged_into`（Id）与 `merged_from`（MergedFrom）；`collection.md` 字段表加两行，`common.md〈并条账〉`、`derived.md〈八〉` 同步。形状照 Book 墓碑（2026-10-13）：墓碑只留 `schema_version／id／type／subtype／title／merged_into／revision／revised_at`，keeper 的 `merged_from` 记被并 id。
- 成员关系只在成员侧，所以并 Collection 时被并者成员的 `contained_in` 改指 keeper（同项已有则合并，保留 `volume_index`／`sub_items`／`details`）；网站 `item-redirect` 读 entry 的 `merged_into`，对 Collection 同样 308（kaiyuanguji-web `item-redirect.ts` 不分类型）。
- `scripts/audit-merge-ledger.py` 支持 `type: collection`（T/L/R 同查）。
- 背景：正式库并条审查规则第 6 条「另立 Collection 墓碑 schema 后再并」；首批是叢書线把同一总目源记录录成两个 Collection 的 7 组。

## 2026-10-19　Work 加 `merged_basis`（草稿库墓碑的并条留痕；schema 补登，不改数据）

- `schema/json/work.schema.json` 加 `merged_basis`（object：`rule`、`at`、`by` 为字符串，`author_as_written`、`indexed_by` 不限类型，不许其他键）；`common.md〈并条账〉` 与 `work.md` 字段表各补一行。
- 背景：并条脚本在保留方位于正式库时不改正式库文件，把被并方的 `indexed_by`、作者异写写进草稿库墓碑的 `merged_basis`。草稿库已有 2696 个这样的墓碑（跨部查重 2287、子部一近重复复核 210、叢書去重 199），此前 check_schema 对它们报 `unknown-field`。
- 正式库没有带 `merged_basis` 的档。

## 2026-10-19　`measure_info` 卷数一律用汉字数字（用户报《永樂大典》显示「22877（阿拉伯數字）卷」）

- 数据：正式库 165 条 `measure_info` 由阿拉伯数字改为汉字数字（158 条形如「1卷」「20卷」，《永樂大典》「22877（阿拉伯數字）卷」→「二萬二千八百七十七卷」，5 条夹全角「０」如「一百０八冊」→「一百零八冊」）；同步改 `index/` 分片里的同一字段。
- 简介：上面 165 条里简介照抄了旧写法的一并改；另 185 条 J11／南北朝批次简介的「某撰，30卷。」「》作6卷，卷數異文」模板句改为汉字数字。《永樂大典》简介「別作二千九百卷、二千二百十一卷、二千八百七十七卷」丢了「萬」且把本数当异数，改为「別作二萬二千九百卷、二萬二千二百十一卷」；《破萬總錄》《大一統志》删去与本数相同的假异数「別作1000卷」。各条 `revision` 记 patch。
- 引文（`indexed_by[].title_info` 等）照原样不动；现代体例的叙述文（如出版册数）不动。
- `schema/json/{work,book,collection}.schema.json` 的 `measure_info` 加 `not` 闸：整串是「阿拉伯数字＋量词」或汉字数字中夹「0／０」即报 ERROR。

## 2026-10-17　entity 各子类型文档加〈真实示例〉，总览加「按类型找示例」入口（用户要求；纯文档＋一条测试）

- `schema/entity/{people,collective,dynasty,reign,office,place,seal,publisher}.md` 开头各加〈真实示例〉小节：2–5 个典型条目，列仓内源档路径与 `index/entities/N.json` 分片路径，并说明各演示什么。
- `schema/entity.md`、`schema/README.md`、`schema/entity/_common.md` 加「按类型找示例」入口表。
- `tests/test_entity_examples.py`（新）：核实示例源档存在、subtype 与所在文档一致、id 在所指 index 分片里，入口表链接都能解析。不改任何字段规则或数据。

## 2026-10-16　新增派生 `index/seals.json`＋`index/seals/<seal_id>/<n>.json`（印章反查表；GUJI-542 P2，Sylvie 核）

- `build/sealindex.py`（新）：由 `Book.provenance[].seal_marks` 派生每枚现行印章的 Book 计数与分页（每页 ≤500）；`build_derived.py` 产出并自校验，`--write-index` 写回仓内；`report.json` 加 `index.seals`（含与手写 `appears_in` 的对账，只报不拦）。
- `verify.py` 加「印章反查表漂移」（计入 FAIL）；`check_schema --build` 跳过这两处（形状不同于 `{id: 条目}`）。
- 说明见 derived.md〈8.3〉。不改任何源记录；现 `seal_marks` 尚无数据，故现有 5 枚印章 `count` 均为 0（回填在 P4）。

---

## 2026-10-16　拆分 `schema/entity.md`：总览＋`schema/entity/` 分档（纯文档；用户要求，Sylvie 核）

- `entity.md` 改为总览（子类型一览、专名硬约束、通用部分概要、校验码索引、旧〈章节号〉对照表）。
- 新增 `schema/entity/`：`people`／`collective`（含官署）／`dynasty`／`reign`／`office`／`place`／`seal`／`publisher`（各含八列字段表、规则、示例、该类型校验码）；`_common`（通用字段）、`_alt-names`、`_dates-external-ids`、`_forbidden-derived`、`_checks`（校验码总表）。
- 旧〈六·四〉〈六·五〉等章节号按 `entity.md`〈五、旧章节号对照〉找；下方旧条目里的 `entity.md〈…〉` 为历史写法，不改。
- 不动 JSON schema 结构与数据；仅 `entity.schema.json`、QA 注释里的路径说明同步。

---

## 2026-10-16　Entity 新增 `publisher`（出版社／刻书机构；GUJI-539 v3，用户当日拍板；Sylvie 核）

- `entity.md` 增〈六·五〉与 K01–K09；`entity.schema.json` 增 `publisher` 子类型及字段（`publisher_kind`／`kind_also`／`dates_basis`／`locations`／`owners`／`status`），其他子类型的「不许带」清单同步加；`entity_subtypes.py` 增 `_check_publisher`（K01–K08）与 K09。
- `alt_names[].type` 增 `堂號`、`牌記名`（23→25 值）。
- `authors[].entity_id`（Work／Book／Collection）说明由 people／collective 放开到 people／collective／publisher（common.md）；现有校验只查悬空，不限类型，无代码改动。
- 取舍（用户定）：不设 `publisher_sub`、`predecessors`、`legal_name`、「書房」类；书坊集群不建；官署、书院一律 collective，不建 publisher；外国出版社暂不收；全称入 `alt_names`（`全稱`）。

---

## 2026-10-15　people 加 `native_place_entity_id`（籍贯回挂地名 Entity；GUJI-237，ai-team#2 Marcus 6182137410）

- `entity.schema.json` 加 `native_place_entity_id`（非空字符串），非 people 子类型的「不许带」清单同步加；`entity.md` 字段表加一行。旧 `native_place`／`native_place_basis` 保留不改语义；缺此字段的旧数据仍合法。
- `check_v2` 增 N01（非 people 或非字符串，ERROR）、N02（不存在或非 place，ERROR）、N03（指向墓碑，WARN，提示跟 `merged_into`），实现在 `.claude/qa/entity_subtypes.py` 的 `check_native_place`，草稿库用 `--ref-root` 指正式库即可解析正式 id。
- 不进 `index/entities`（同 `native_place` 不入索引）；网站展示（EntityPage 读该 id 链到地名页）另案，不在本次。

## 2026-10-13　Book 加 `merged_into`（墓碑，用户定「Schema 口径放行，Book 墓碑用 A」；GUJI-89 薈要重复 Book 合并）

- `book.schema.json` 加 `merged_into`（Id）；`book.md` 字段表加一行。墓碑只留 `schema_version／id／type／title／work_id／merged_into／revision／revised_at`，与 Work 墓碑同形；keeper 的 `merged_from` 记被并 id。网站 `item-redirect` 读 `merged_into`，对 Book 同样 308。

## 2026-10-12　删一次性脚本（overview#568 B1b，book-index#162）

- 删 `scripts/`（`oneoff` 6 个、`a2`／`a3`／`b2`／`d` 4 个）、`.claude/qa/s5/`、`s3_collection_count.py`、`audit_biejii_dup.py`；来历一句话见 `.claude/qa/known-issues/oneoff-删除记录-20261012.md`。
- 登记不删：`.claude/qa/s2/`、`s4/`（测试依赖），`s1/`、`b5/`、`rh/`（可复用工具）。

## 2026-10-12　`legacy.md` 重写；`check_v2` 增已知例外清单（overview#568 B1a，book-index#160）

- `schema/legacy.md` 重写为三节（已删／有意保留／还没清），不再列文件行号。
- 新增 `.claude/qa/check_v2_allow.txt`，`check_v2.py` 读它把已核实的例外 WARN 降为 INFO；承平、鳳凰两条未核实，仍报 WARN（核对卡 overview#578）。

## 2026-10-11　`entity.schema.json` 删 `birth_year`／`death_year` 占位（overview#506 B 第一批 3/3）

- 源档 Entity 的 `birth_year`／`death_year` 已 0 个文件（B2），schema 里的 `null` 占位（`x-legacy`）及各子类型「不许带」清单里的两项一并删；schema 本就 `additionalProperties: false`，此后源档再带这两键即 ERROR。`index/` 里的同名键（网站读，由 `dates.birth`／`dates.death` 推出）不受影响。
- `derived.md`、`entity.md` 里对应说明改为「读 `dates.*`」；`entity_merge.py`／`mergework.py` 里指向已删 `migrate_v2.py` 的提示语改掉。

## 2026-10-11　build 删旧容忍（overview#506 B 第一批）

- `build/build_derived.py`：删过渡期旧反向欄并集（`Work.books`、`Entity.works`、`Collection.books`／`contained_works`）、`legacy_flag`、记录内 `_promoted_to`／`promoted_to` 兜底（`promoted_to` 只取 `promotions/`）、`classification` 旧形回退（无 `classification/` 目录时卡片不带分类）、`has_text_lost_work`／`has_text_gained_work`（源 `_has_text` 已无）。`source_checks` 只剩一条：源档任何 `_` 起首字段即报错（`source_fields` 只剩 `unknown_underscore_fields`／`unknown_underscore_where`）。`--strict` 现恒为真，命令行参数保留为空操作。
- `build/v2common.py`：删 `LEGACY_DERIVED`、`LEGACY_REVERSE`。
- 契约（〈二〉到〈九〉的产物）不变；`report.json` 不属契约。数据 0 改动。

## 2026-10-10　删 `birth_year`／`death_year`（book-index#139 B2）

- 依据 book-index#139（B2）：Entity 的 `birth_year`／`death_year` 已删净（10-11 核：Work／Book／Collection／Entity 各类 0 个文件）。展示与索引读 `dates.birth`／`dates.death`。
- `entity.md`、`legacy.md` 中两键由「并存」改为「已删」；`schema/json/entity.schema.json` 的 `null` 占位保留，读时按缺省。

## 2026-10-10　`cbdb_aliases` 改名为 `cbdb_id_alt`（book-index#133 A1）

- `external_ids.cbdb_aliases` 改名为 `external_ids.cbdb_id_alt`，值不变；删 `cbdb_aliases_note`。`entity.md`、`schema/json/entity.schema.json` 同步去掉旧键（旧键 0 个文件）。

## 2026-10-10　收回 `_has_text`／`_has_collated` 源档豁免（overview#507 工作包 E）

- 源档已无这两键（book-index#141 删净）。`.claude/qa/check_v2.py` 去掉 `UNDERSCORE_EXEMPT`、`build/v2common.py` 去掉 `SOURCE_UNDERSCORE`、`build/build_derived.py` 源检不再放行：源档任何 `_` 起首字段（含这两个）一律报错（check_v2 V01；`build_derived --strict` 的 unknown_underscore_fields）。
- `build_derived.py` 的 `--text-index` 仍可不给（旧行为＋警告），本包未动；是否改为必给待经理定。**已定（Mason 10-10）：必给**，见 book-index#144。
- `build/migrate_v2.py` 的 M3 仍把旧 `has_text`／`has_full_text`／`has_collated` 折进 `_has_text`／`_has_collated`（历史迁移，已跑完）；重跑会产出被新规则拦下的记录，测试样本已在 M3 后手工移掉。

## 2026-10-10　`_has_text`／`_has_collated` 改从 book-text 推（overview#506 工作包 C）

- `build/build_derived.py` 新参数 `--text-index <book-text>/index/texts`；给了，entry 的 `_has_text`／`_has_collated`、卡片 `txt`、`index/` 的 `has_text`／`has_collated` **统一口径**：resources 含 `text`（Work 并其 Book）或 book-text 有该 id 且版本 `quality` 不是 `none`／`placeholder`；`_has_collated` 看 `kind ∈ {collated, self_collated}`；id 沿 `merged_into` 解析，悬空 id 写入 `report.json` 的 `dangling_text_ids`。源档旧值不再算。不给＝保持旧行为并警告。
- `report.json` 新增 `text_index`（接入统计、丢掉的 Work 清单 `has_text_lost_work`）。
- 文档同步：`derived.md`、`text-files.md`、`legacy.md`、`build/README.md`。
- 待办：`index/texts` 条目现不带 `quality`（在 `manifest.json`），需文本总管让 `build_texts_index.py` 写入，否则 `placeholder`／`none` 版本过滤不生效。

---

## 2026-10-09　Entity 并条一律写墓碑（overview#409）

- `.claude/qa/entity_merge.py`：被并方不再删档，改写为墓碑（只留 `schema_version`、`id`、`type`、`subtype`、`primary_name`、`merged_into`、`revision`、`revised_at`）；新增 `--by`（`merged_in.by`）；拒绝把墓碑当 loser 或 keeper。回归测试同步改。依据：目录经理 10-09（徐光啓并入徐光啟时发现原脚本删档）。
- `schema/entity.md`〈merged_into〉与〈并条〉两处记明「并条一律写墓碑、不删档」。
- 核对结论：网站 `/item/<id>` 按记录上的 `merged_into` 308 跳到留存方（kaiyuanguji-web `item-redirect.ts`），Entity 同样适用；check_schema、check_v2 对墓碑不报；build 仍把墓碑（Work 395、Entity 2）列入 `index/`；目录经理定不排除，`derived.md`〈八〉记「index 含墓碑条，检索端自行过滤」。
- `.claude/qa/verify.py`：works 索引的 dynasty 口径改为「第一个有朝代的作者，无则顶层」，与 build（book-index#75）一致；此前按 `authors[0]` 算，报 14 条假漂移。

## 2026-10-08　格式定义终版（overview#496）

文档：
- 新建 `schema/` 目录作为格式的唯一权威：README、common、work、book、collection、entity、classification、promotions、text-files、derived、legacy、cataloging-rules、本档，以及 `json/` 下的 JSON Schema 2020-12 与校验脚本 `schema/check_schema.py`。
- `SCHEMA.md` 缩成指向 `schema/` 的目录页；`book-index-draft/SCHEMA.md` 照旧只是指针。
- 文档改为简体中文；字段值、枚举值、引文、例子照数据原文。
- 派生字段的精确形状收回本仓（[derived.md](derived.md)），以 build 现行产出为准，不再引用 overview 的设计文档。

裁定（目录经理 10-08，overview#496）：
- `authors[].role` 是开放词表（录志书原文的责任方式），必填、非空、汉字；有专门含义的值为 `撰`、`舊題撰`、`託名`。英文 `author` 列入修正方案。
- `authors[]` 正式可选键：`source`、`name_basis`、`dynasty_basis`、`role_basis`、`original_name`、`note`；`cbdb_*` 与其余少量键为旧（暂留）。
- `indexed_by[]` 补入正式可选键 `author_info`、`edition`、`volume`、`page`、`juan`、`note`、`section_basis`、`catalog_no`；`merged_from`、`text`、`self_note`、`commentaries`、`comment`、`category`、`additional_comment`、`link_basis`、`ai_note` 为旧（暂留），保留不删。
- `resources[].types` 定为闭集 `image`｜`text`｜`physical`｜`catalog`｜`annotated`；单值 `resources[].type` 为旧（暂留）。补记 `short_name`、`volumes`、`expected_volumes`、`root_type`、`color_mode`、`metadata` 等既有键。
- `revision` 正式库必填，草稿库可省（升格时 bim 补 `"1.0.0"`）。
- `Collection.contained_in` 正式形状定为对象形 `{id}`，与 Book、Work 一致；现存字符串形列为旧写法，读者在数据改完前两种都认。
- 派生字段以 build 现行产出（契约 3）为准；早期设计里的 `_members_total`、`rel`／`dir`、150／300 分页、`_incoming`、`_works` 分页、`_catalogs` 的 `source_bid` 键作废。
- 规范里写的写入口 `bim link`、`bim classify`、`bim build` 尚未实现（bim 无这三个子命令），文档改为如实写「规划中」，现由 `check_v2.py` 与 build 自校验把关。
- 录入判准移入 [cataloging-rules.md](cataloging-rules.md)；整理本、辑佚档的格式见 [text-files.md](text-files.md)（两类文件已不在本仓）。

按现行代码与数据订正的旧文档说法（不改数据、不改代码）：
- promotions 一律指分片 `promotions/`，不再写整档 `promotions.json`。
- `related_works` 成对词是 6 对（`part_of`、`studies`、`contains_text_of`、`preceded_by`、`adapted_from`、`pseudepigraph_of`），不是 4 对；`adapted_from`、`pseudepigraph_of` 不是单向词。
- `_lineage_graph_ref` 的值是路径字符串 `"lineage/<work_id>.json"`；`lineage/<work_id>.json` 是 build 汇出的 `{work_id, nodes, edges}`，不是「原样取自源」。
- 草稿库 `_build` 的 `catalog/` 页元素、`_hubs.json` 的 `t` 等照实记录，见 derived.md。
- index 中 Entity 条目的 `type` 是小写 `entity`，Work／Book／Collection 首字母大写。
- 正式库 id 长度：Book 10 字符，Work、Collection、Entity 12 字符（不补前导零）；草稿库 13 字符。
- 路径分片 `{c1}/{c2}/{c3}` 是 id 末三字符按原序。
- `dynasty_basis`、`period_basis` 实为自由文本（宜以代码起首），不是闭集。
- `Work.juan_count.unit` 尚未回填（0 条）；Book 已有。
- 旧附三待定项已结：`Work.collections`（0 条，并入 `contained_in`）、`Entity.aliases`（0 条，并入 `alt_names`）、`ai_note_fix` 等三键（0 条，并入 `ai_note`）、武英殿 sidecar 顶层信息（sidecar 已于 M6 全部删除）、志书成员页（overview#468：暂不做，`catalog/` 照常产出）。

## 2026-10-08　build 契约 3（book-index#41）

- Book、Collection 的产物加 `_related`：对称关系两侧的并集，每项带 `t`、`relation:"related"`、`direction`。纯增量，overview#458 已通知网站经理。

## 2026-10-08　promotions 分片（book-index#43）

- 根目录整档 `promotions.json` 切成 `promotions/<草稿 id 末 2 位>.json`，每片形状同原整档；整档删除，不双写。读写一律经 bim `PromotionsStore`／`load_all` 或 build `read_promotions_raw`。

## 2026-10-07　专名子类型（overview#464）

- Entity 新增 `reign`、`office` 子类型，`dynasty`、`place` 转正；`collective` 加 `collective_kind`，官署（`collective_kind=官署`）立两层＋合称结构。
- `alt_names[].type` 增 10 项（`簡稱`、`合稱`、`避諱`、`別稱`、`雅稱`、`全稱`、`異寫`、`舊稱`、`異稱`、`今名`），增 `alt_names[].ambiguous`。
- 专名四类的 `external_ids` 只许 `wikidata_id`；不存任何 `cbdb_*`、`chgis_id`、`dila_*`；地名不带坐标。
- 规范朝代名表与 dynasty 条目逐字一致（139 条）；高麗自朝鮮拆出。
- `check_v2.py` 加 E1、D1–D3、R1、A1、O、P、I 系列校验码。
- build 契约 2：专名派生字段（`_children`、`_ancestors`、`_reigns`、`_dynasty`、`_ruler`、`_index_in_reign`、`_same_name`、`_compounds`、`_subordinates`、`_members`、`_offices`、`_span`、`_dynasty_id`、`_dynasty_candidates`）与 `dynasty_reign_keys.json`、`office_keys.json`、`place_keys.json`。

## 2026-10-07　`authors[].role` 必填扩至 Book、Collection；Entity 套 revision（overview#468）

- `check_v2.py` V08 扩至 Book、Collection。
- Entity 也套 `revision`，缺者统一补 `"1.0.0"`。
- 志书成员页（`_member_catalog`）暂不在网站用，`catalog/` 照常产出。
- `Collection.related_collections` 只能写丛编 id 字符串。

## 2026-10-07　`schema_version` 必填；`description.sources` 两种形状（overview#473）

- Work／Book／Collection／Entity 的 `schema_version` 必填，值为整数 `1`（V15）。
- `description.sources[]` 的元素可为字符串或对象，长期并存（V16）。

## 2026-10-07　schema-v2（overview#451、#459）

- 一个事实只写一次：源档只存关系的一侧，反向、计数、对方题名由 build 生成。
- 成对关系只写规范方向；对称关系存 id 较小一侧。
- 源档不写 `_` 起首字段（`_has_text`、`_has_collated` 暂留）；派生字段只在 `_build/entry/` 里。
- 删除 `Work.books`、`Collection.books`、`Collection.contained_works`、`Entity.works`、`related_works[].title`、反向关系词、`commentary_on`、`related_to`。
- 分类移出 Work，改为 `classification/<分类法>/` 目录；Collection 不分类；取消「未分類」占位节点；成员行不存 `basis`。
- `Work.contained_in[]` 加 `group`、`details`；`Book.contained_in[]` 加 `sub_items`；sidecar 对照表并入记录后删除。
- `Work.preferred_book` 取代 `Work.books` 的手排顺序。
- 迁移 M0–M6 在两库跑完；迁移不改 `revision`／`revised_at`。
- `index/` 改由 `build/build_derived.py` 生成；build 产物契约 v1（overview#458）。
