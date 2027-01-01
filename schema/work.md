# Work（作品）

一部作品的抽象知识内容，不随版本而变。版本是 Book（[book.md](book.md)），一部书数个藏本＝一个 Work、数个 Book。
什么样的东西立一条 Work、原典与注本怎么分、同题二条何时并，见 [cataloging-rules.md](cataloging-rules.md)。

字段表体例见 [README.md §八](README.md#八字段表体例)；共用对象（Author、IndexEntry、Resource 等）见 [common.md](common.md)。实测为 2026-11-02 正式库全量普查（Work 249,778 条，含 4 条墓碑；提交 bcda9fc4ae0）。字段审查报告见 `/mnt/project-files/总目/schema审查/S1-Work与Collection.md`。

---

## 一、字段表

| 字段 | 类型 | 必填 | 性质 | 含义 | 取值 | 谁写 | 例 |
|---|---|---|---|---|---|---|---|
| `id` | string | 必填 | 原生 | 记录 id | base36 小写；正式库 12 字符、草稿库 13 字符（见 README §四） | bim | `"d59f2mp0flz6"` |
| `type` | string | 必填 | 原生 | 记录类型 | 恒为 `"work"` | bim | `"work"` |
| `schema_version` | integer | 必填 | 原生 | 记录格式版本 | 恒为 `1` | bim | `1` |
| `title` | string | 必填 | 原生 | 规范题名 | 繁体 | 录入 | `"周易"` |
| `subtype` | string | 可选 | 原生 | 作品细类 | `book`（缺省，可省）｜`poem`｜`ci`｜`qu`｜`fu`｜`article`｜`chapter`｜`inscription`｜`document`｜`modern_study`，见 [§三](#三subtype) | 录入 | `"chapter"` |
| `additional_titles` | array<string> | 可选 | 原生 | 同书异名 | 字符串数组 | 录入 | `["春秋左氏傳"]` |
| `original_title` | string | 可选 | 原生 | 条目原题（与规范题不同时） | 原文照录 | 录入 | `"毛詩義問"` |
| `incipit` | string | 可选 | 原生 | 首句（单篇诗文用）：与题名、首位作者一起作去重键，同题之作（無題、雜詩、古風其N）靠它区分 | 原文首句，繁体，不带标点结尾 | 录入 | `"八月湖水平"` |
| `title_basis` | string | 可选 | 原生 | 改题的依据 | 自由文本 | 录入 | |
| `title_emendation` | object | 可选 | 原生 | 题名订补（志书原文有缺字、衍字时） | `{raw, emended?, fill?, status, basis}`；`status` ∈ `已補`｜`去衍空`｜`闕疑`；`fill` 为补入的字（可为 `null`） | 录入 | `{"raw":"康泓道人單道開傳","emended":"單道開傳","status":"已補","basis":"…"}` |
| `authors` | array<Author> | 条件：有责任者时必填 | 原生 | 责任者 | 见 [common.md〈Author〉](common.md#一authorauthors-的元素)；**`role` 必填** | 录入 | `[{"name":"蘇軾","role":"撰","dynasty":"北宋"}]` |
| `dynasty` | string | 可选 | 原生 | 作品成书朝代（显示用） | 规范朝代名，见 [common.md〈朝代与时代轴〉](common.md#九朝代与时代轴) | 录入 | `"北宋"` |
| `dynasty_basis` | string | 可选 | 原生 | 朝代判定依据 | 自由文本，宜以代码起首（同上）。只在朝代是判断出来的时候写，推得出来的不写；不再校验缺失（2026-11-03 用户定） | 录入 | `"author_propagation"` |
| `period` | string | 可选 | 原生 | 时代轴 | 12 值，见 common.md | 录入 | `"song"` |
| `period_basis` | string | 可选 | 原生 | 判定依据 | 自由文本。只在时代是判断出来的时候写，推得出来的不写；不再校验缺失（2026-11-03 用户定） | 录入 | `"據 authors[0].dynasty「北宋」"` |
| `period_upper` | string | 可选 | 原生 | 时代上限 | 12 值 | 录入 | `"song"` |
| `period_upper_basis` | string | 条件：有 `period_upper` 时必填 | 原生 | 上限依据 | 自由文本 | 录入 | `"catalog_bound：…"` |
| `region` | string | 可选 | 原生 | 地区（方志类用：区分跨地同名县志）。层级以 `/` 分隔，照录《中國地方志總目提要》(1996) 的省／地区节点 | 非空字符串，原文照录，不做规范化；暂只方志 Work 写 | 录入 | `"浙江省/麗水地區"` |
| `subject_place_ids` | array<id> | 可选 | 原生 | 所志之地：方志、山水志、寺观志、游记所记的 place 条（2026-12-06 新增；暂只方志写，跨朝条优先，因志书常跨朝） | 非空数组、无重复；每项是存在、未并（非墓碑）的 place Entity id（校验 W-P01）。不替代 `region`（原文照留，两者不互相覆盖，不做一致性校验）；写入须有依据（书名＋`region` 核对） | 录入 | `["hixicabv13j6"]` |
| `description` | Description | 可选 | 原生 | 面向读者的介绍 | 见 common.md | 录入 | |
| ~~`juan_count`~~ | | | | 已删（S1-H 计量合一，2026-11-03）：数与单位在 `measures[]`，卷数由 build 取 `measures` 里第一个 `unit=卷` 的项派生 | | | |
| `measures` | array<object> | 可选 | 原生 | 多维计量（**计量真源**：2026-11-03 起 `juan_count` 已并入此处并删除；读者取第一个 `unit==卷` 的项；`number=0` 仅表「不分卷」，不作占位） | `[{number, unit, note?}]` | 录入 | `[{"number":10,"unit":"卷"}]` |
| `measure_info` | string | 可选 | 原生 | 计量显示文本 | 自由文本 | 录入 | `"十卷"` |
| `additional_works` | array<object> | 可选 | 原生 | 主体之外各自计卷的部分 | `[{book_title, n_juan?}]` | 录入 | `[{"book_title":"附錄","n_juan":1}]` |
| `publication_info` | object | 可选 | 原生 | 成书／刊行信息 | 见 common.md〈publication_info〉 | 录入 | `{"year":"明"}` |
| `loss_status` | string | 可选 | 原生 | 存佚：本书之文今日尚存几何 | `lost`｜`partially_extant`｜`extant`｜`undetermined`，见 [§二](#loss_status存佚) | 录入 | `"lost"` |
| `loss_status_evidence` | object | 可选 | 原生 | 存佚证据（2026-11-04 起取代 `loss_status_basis`／`loss_status_note`） | `{basis?, note?}`：`basis` 判定依据（自由文本）、`note` 说明（如查无辑本的过程）；至少一项 | 录入 | `{"basis":"《隋志》不著录，久佚"}` |
| `authenticity` | string | 可选 | 原生 | 真伪：只在确定是伪书时写 | 唯一值 `forged` | 录入 | `"forged"` |
| `authenticity_basis` | string | 条件：有 `authenticity` 时必填 | 原生 | 判伪依据（引提要或解题原文，逐条可验） | 自由文本 | 录入 | |
| `indexed_by` | array<IndexEntry> | 可选 | 原生 | 被目录书／志书著录（本侧是被著录的一侧） | 见 [common.md〈IndexEntry〉](common.md#二indexentryindexed_by--emendated_by-的元素)；`source_bid` 须指向存在的志书 Work；顺序有意义，不可按内容去重 | 录入 | |
| `emendated_by` | array<IndexEntry> | 可选 | 原生 | 被考证／校勘类著作订正 | 同上 | 录入 | |
| `contained_in` | array<object> | 可选 | 原生 | 本作品收入哪些丛编（成员一侧；**Work∈Collection 的唯一存储侧**） | 每项 `{id, volume_index?, order?, group?, details?}`，见 [§四](#四contained_in) | 录入 | `[{"id":"8rlcsybg2hhh","volume_index":"第6卷","order":15}]` |
| `related_works` | array<object> | 可选 | 原生 | 与其他记录的关系（规范方向一侧） | 每项 `{id, relation, note?, volume_index?, order?}`（后两项只许 `collected_in`）；`relation` 只用 [§五](#五关联词表) 的「源档可写」词；**不写 `title`** | 录入 | `[{"id":"d59f2mp0flz4","relation":"contains_text_of"}]` |
| `version_graph` | object | 可选 | 原生 | 人工策展的版本传承图配置 | 见 [§六](#六version_graph) | 录入 | |
| `resources` | array<Resource> | 可选 | 原生 | 外部资源 | 见 common.md〈Resource〉 | 录入 | |
| `resource_groups` | object | 可选 | 原生 | 资源组说明 | 见 common.md | 录入 | |
| `sources` | array<Source> | 可选 | 原生 | 数据来源 | 见 common.md（现存 5 条，皆空数组） | 录入 | |
| `collection_scale` | object | 可选 | 原生 | 丛书类作品的规模（作为本库著录进度尺） | `{stated, books, source, indexed_in_库, note}`：`stated` 原文、`books` 所辑书数、`indexed_in_库` 库中已著录数（4 条） | 录入 | `{"stated":"五百九十三種七百三十八卷","books":593,…}` |
| `appendix` | array<object> | 可选 | 原生 | 附录说明 | `[{title, text}]`（1 条） | 录入 | |
| `current_location`、`page_count`、`zhsy_retrieved_at` | — | **不写** | 已删 | 2026-11-02 实测 0 条，已从 JSON Schema 删除（写了会报 ERROR） | — | — | |
| `merged_into`、`merged_basis` | — | 墓碑 | 原生 | 并条账，只在墓碑上（`merged_in`／`merged_from`／`merge_history` 已于 2026-11-03 删除） | 见 [common.md〈并条账〉](common.md#七并条账) | bim、录入 | |
| `ai_note` | — | 可选 | 原生 | 共通字段 | 见 common.md〈共通管理字段〉 | 录入 | |
| `revision`、`revised_at` | string | `revision` 正式库必填 | 原生 | 共通字段 | 见 common.md | bim | `"1.0.0"` |
| `_has_text`、`_has_collated` | boolean | **不写** | 已删 | 有全文／有整理本；实测 0 条，已从 JSON Schema 删除；产物由 build 从 resources＋book-text 推（check_v2 V01 报） | 见 [legacy.md](legacy.md) | build | |
| 其余 `_` 起首 | — | **源档不写** | 派生 | `_books`、`_edition_count`、`_related`、`_catalogs`、`_authors`、`_collections`、`_classifications` 等 | 见 [derived.md](derived.md) | build | |
| ~~`books`~~ | — | **不写** | — | 版本列表：由 `Book.work_id` 反查 | — | — | |
| ~~`classification`~~ | — | **不写** | — | 分类：写在 `classification/` 类档 | 见 [classification.md](classification.md) | — | |

### 示例

```json
{
  "schema_version": 1,
  "id": "1evd0000000ab",
  "type": "work",
  "title": "周易鄭玄注",
  "authors": [{"name": "鄭玄", "role": "注", "dynasty": "東漢", "entity_id": "1j9…"}],
  "dynasty": "東漢",
  "period": "qin-han",
  "period_basis": "據 authors[0].dynasty「東漢」",
  "measures": [{"number": 9, "unit": "卷"}],
  "measure_info": "九卷",
  "loss_status": "partially_extant",
  "indexed_by": [
    {"source": "隋書經籍志", "source_bid": "1ev…", "title_info": "周易九卷後漢大司農鄭玄注", "summary": "…", "section": "經部/易"}
  ],
  "related_works": [{"id": "1evl7l48e27ls", "relation": "contains_text_of"}],
  "revision": "1.0.0",
  "revised_at": "2026-10-07"
}
```

它在 `_build/entry/1evd0000000ab.json` 里会多出 `_related`（含《周易》题名、方向 `out`）、`_catalogs`（隋志的题名与朝代）、`_authors`（鄭玄的 Entity 摘要）、`_classifications`（若在某类档里）等；《周易》的产物里则出现一条方向 `in` 的 `text_carried_by` 指向本条——**《周易》的源档一个字不动**。

---

## 二、各字段细则

### `loss_status`（存佚）

只有一根轴：**本书之文今日尚存几何**。字段不存在＝今存或未考，不必说明。三档，**不看有没有辑本**，只看别处读不读得到本书的文字（2026-12-01 用户定，简化旧判准）：

| 值 | 中文 | 界说与判准 |
|---|---|---|
| `extant` | 传世 | 传本流传至今，基本完整。只在需要推翻既有推定时才明写 |
| `partially_extant` | 部分流传 | 传本不全（残卷、缺卷），**或**传本已无而别的书里有引用——类书、古注所引，**不管有没有人辑成辑本** |
| `lost` | 全佚 | 志书著录其名而已，几乎没有直接引用 |
| `undetermined` | 未详 | 考过而不能定。与「字段不存在」有别——后者是未考 |

- **辑本是另一部 Work，它自己的存佚按它自己判**（辑本今存即 `extant`），不抄原书的；原书与辑本的关系用 `related_works` 的 `derived_from`（辑本→原书，单向，只写辑本一侧），见〈关联词表〉。
- 推断标注（只据著录来源推出、未逐条覆核者）在 `loss_status_evidence.basis` 里写明依据与日期。

- 志书原文的「佚」字**不即** `lost`。目录学传统之「佚」指传本失传，与本字段之轴不同；志书所判记在 `indexed_by[].attested_status_raw`，本字段记本库之判，二者分立。
- 残存不用 `fragmentary`：西方书目学的 fragmentary 专指「只靠他书征引之断片存世」，而 `partially_extant` 兼含传本残卷与征引断片。
- **不入本枚举**的三件事：**出土**是路径不是状态（原书久佚而赖简帛复见者，状态即 `extant` 或 `partially_extant`，出土之事由该 Work 的 Book 与「出土简帛」Collection 承载）；**有辑本**不单独成一档（有辑本者按上表判，多半是 `partially_extant`）；**真伪**是另一轴，由 `authenticity` 承载。

### `authenticity`（真伪）

```json
"authenticity": "forged",
"authenticity_basis": "（引提要或解题原文，逐条可验）"
```

**只有一个值 `forged`，且只在确定是伪书时才写；省略即无此疑义**——这是绝大多数。不设 `genuine`（设了就得给全库填）。只标异常，不标正常。

「舊題某某撰」不是伪书，不要往这个字段里塞：

| | 说的是什么 | 怎么记 |
|---|---|---|
| 舊題撰人 | 撰人之题不确，书本身不假 | `authors[].role = "舊題撰"`，舊題撰人与实际撰人并列 |
| 伪书 | 书是后人伪造而托之于古 | `authenticity: "forged"` |

如《西京雜記》`1ev3bcikfdiww`：`authors[0]` 劉歆·漢·舊題撰，`authors[1]` 葛洪·東晉·撰。二人并列，一层不丢。实测：舊題撰人 327 条，真伪书约 100 条。

与 `period`：`period` 一律标成书时代（实际撰人之时），`period_basis` 写明「舊題某某（某代），實某代作，據某某」。如《關尹子》：`period: song`、`authenticity: forged`、`authors[0]` 尹喜·先秦·舊題撰——三层信息各得其所。判伪的方法（判伪三戒）见 [cataloging-rules.md](cataloging-rules.md)。

### `additional_titles`

同书的其他常用书名（别名、异称）：如《左傳》＝《春秋左氏傳》＝《左氏傳》＝《春秋左傳》；《春秋古經》＝《古文春秋經》。与 `Entity.alt_names` 平行，但 Work 只存名称字符串，不分类型。检索应匹配 `title`＋`additional_titles` 全集。

---

## 三、`subtype`

| 值 | 含义 | 例 |
|---|---|---|
| `book`（缺省） | 独立成书的作品 | 《漢書》《論語》《紅樓夢》 |
| `poem` | 诗（shi poetry） | 《春望》《宿王昌齡隱居》 |
| `ci` | 词（ci, song lyrics） | 《水調歌頭·明月幾時有》 |
| `qu` | 散曲（sanqu） | 《天淨沙·秋思》 |
| `fu` | 赋（fu, rhapsody），含楚辭体（騷） | 《秋聲賦》《幽通賦》 |
| `article` | 文（prose）：单篇文章 | 《陳情表》《岳陽樓記》 |
| `chapter` | 书中被单独拎出研究、索引的章节 | 《漢書·藝文志》《史記·太史公自序》 |
| `inscription` | 铭刻：刻铸、书写在器物上而不成篇章的铭文（金文、甲骨卜辞、造像题记、题名、匾额、楹联等） | 毛公鼎銘、「四方風名」卜辭 |
| `document` | 文书：行政文书、契约、簿籍、书信实物等档案性质的文字 | 里耶秦簡某牘、敦煌契約 |
| `modern_study` | 现代研究著作：今人（民国以来）撰写的研究、整理、工具书类著作，**不是古籍**。只在库里留一条记录供引用，不公开其文本 | 《四庫全書總目彙訂》（魏小虎） |

判定：
- 缺省即 `book`，可不写；志书录入的绝大多数是书。
- 明确是书中一章且被单独索引（有 `related_works` 的 `part_of`）→ `chapter`。
- 单位是「篇」且数为 1、或属集部别集的单篇文章 → `article`。
- 单位是「首」或为诗 → `poem`；词 → `ci`；散曲小令、套数 → `qu`；赋、騷 → `fu`。
- 单篇诗文（poem／ci／qu／fu／article）只按这五类分，不再分下一层文体（用户 2026-11-14 定）；不进四部分类。收录方案见 ai-team `domain/目录与资源/设计/2026-11-单篇诗文收录方案.md`。
- 碑文、墓誌、祭文、記、序等成篇的文章，即使只见于石刻或简帛，仍用 `article`；刻石的诗用 `poem`。只有装不进诗文五类的短铭才用 `inscription`，档案性质的才用 `document`（用户 2026-11-30 定）。这两类同样不进四部分类，网站按单篇对待。方案见 ai-team `domain/目录与资源/设计/2026-11-金石简帛等非书籍载体录入调研与计划.md`。
- **`modern_study`（2026-01-01 新增，用户定）**：现代人的研究著作，库里只需要能被 `studies`、`sources` 等引用到的 Work 一条，**不录 Book 版本，不挂文本，不进四部分类**。写法：`subtype: "modern_study"`，`period: "modern"`，`dynasty: "現代"`，撰人照常写 `authors`（`role` 按著录，如「撰」「編」，`dynasty` 写「現代」）。作品数、单篇数、subtype 直方图、有文本／有书影、四部目录等**所有古籍统计一律剔除**（build 的 `stats.json` 另给 `modern_study` 计数；网站统计脚本跳过）。凡古籍的现代整理本、点校本、影印本仍是该古籍 Work 下的 Book，不属此类。多册的书按整部录一条，册号不入题名。
- `chapter` 按需创建：不要把《漢書》每一篇志都拆成 Work，只有被单独研究或作为目录书索引的才建（《漢書·藝文志》要被引作 `source`，所以单独建；《漢書·地理志》未被索引就不建）。

实测正式库：缺省 116,544、`article` 2,525、`poem` 320、`chapter` 110、显式 `book` 28。

---

## 四、`contained_in`

本作品收入哪个丛编。**成员关系的数据跟着成员走**：丛编档里不列成员，丛编的成员列表由 build 从成员一侧反查（`Collection._members`）。丛编增减成员不改丛编档。

| 字段 | 类型 | 必填 | 含义 | 取值 | 例 |
|---|---|---|---|---|---|
| `id` | string | 必填 | 丛编 id | Collection id | `"8rlcsybg2hhh"` |
| `volume_index` | integer｜array<integer>｜string | 可选 | 本作品在该丛编里的册次／卷次 | 整数、整数数组，或原文字符串（如 `"第6卷"`） | `3` |
| `group` | string | 可选 | 本作品在该丛编里所属的组 | 丛编内自定的组键（实测：`hanzhi_yiwenzhi`、`non_hanzhi`） | `"hanzhi_yiwenzhi"` |
| `order` | integer（≥1） | 可选 | 本作品在丛编原书中的次序，build 据以给成员排序（派生为 `ord`） | 正整数；取代旧写法 `details: "叢編原序 N"`（数据已于 2026-11-04 迁完，build 只认本字段） | `15` |
| `details` | string | 可选 | 说明文字 | 自由文本（不再承载原序，原序见 `order`） | |

Book 的 `contained_in` 多一个 `sub_items`，见 [book.md](book.md)。

---

## 五、关联词表

`related_works[]` 的每一项 `{id, relation, note?, volume_index?, order?}`：`id` 是对方记录（Work，`collected_in` 时也可是 Collection）。

`collected_in` 项可带位置（单篇诗文用，用户 2026-11-15 定「方案 A」）：`volume_index` 卷次（形同 `contained_in.volume_index`：整数、整数数组或原文字符串），`order` 卷内次序（正整数）。build 据此在被收入的总集／别集 Work 上生成篇目分页 `_contents`（见 [derived.md](derived.md)）。别的关系词不得带这两项（JSON schema 拦）。例：`{"id":"d59f2n69x3ia","relation":"collected_in","volume_index":160,"order":5}`＝收入《全唐詩》卷一百六十第五首。

**存储方向决定源档写不写这个词。** 成对关系只在规范方向一侧写一次，反向词只出现在构建产物的 `_related` 里（`direction: "in"`）。对称关系存 id 较小的一侧。规划中的写入口 `bim link A B <relation>`（按规范方向与小 id 规则落笔）尚未实现；现在手写或脚本写，由 `check_v2.py` V04／V05／V07／V13 把关。

### 成对关系（6 对）

| 源档写（规范方向） | 反向词（只在产物里） | 含义 |
|---|---|---|
| `part_of`（部分 → 整体） | `has_part` | 整体与部分：**确系同一本书之内**的篇卷，如《繫辭》之于《周易》。版本附属部帙（外集、别集、附录之属）不走此路，见 cataloging-rules.md〈版本附属部帙〉 |
| `studies`（注本、研究 → 原典） | `studied_by` | 本书研究、注解、考证某书 |
| `contains_text_of`（承载者 → 被承载的原典） | `text_carried_by` | 本书载有某书之全文（注本载原典之文；一部原典下可有近千承载者，所以不存在原典一侧） |
| `preceded_by`（续作 → 前作） | `followed_by` | 续作与前作 |
| `adapted_from`（改编者 → 原作） | `has_adaptation` | 改编自 |
| `pseudepigraph_of`（伪托之作 → 所托之书） | `has_pseudepigraph` | 伪托于某书 |

### 对称关系

| 词 | 存储 | 含义 |
|---|---|---|
| `related` | 存在 id 较小的一侧（字符串比较）；另一侧由 build 在 `_related` 补出同词 | 泛关联，语义不明确时的兜底；两侧原各有 note 者拼成一条 `note`（以「；」分隔） |

### 单向关系（6 个，只写一侧，无反向词）

| 词 | 含义 |
|---|---|
| `collected_in` | 收入某汇编（指 Work 或 Collection）；可带 `volume_index`／`order` 记卷次与次序 |
| `derived_from` | 由某书辑出、改编而成。**辑本→原书用此词**：辑本立独立 Work，写在辑本一侧，一书多辑则几部辑本各指同一原书，一部辑本辑数书则写多条（2026-12-01 定） |
| `excerpted_from` | 摘录自 |
| `source_of` | 为某书之所本 |
| `suspected_same` | 疑与某条同书，待考 |
| `same_entry` | 书目中同一条著录 |

单向词的对面在产物 `_related` 里以**原词**、`direction: "in"` 出现（不另生成 `_incoming`）。需要在对面留痕时**不要**手写反向。

### 不写的词

- 反向词 `has_part`、`studied_by`、`text_carried_by`、`followed_by`、`has_adaptation`、`has_pseudepigraph`（`check_v2.py` V04）。
- 已归并的旧词：`commentary_on` → `studies`，`related_to` → `related`（V05）。
- 不在上表的词一律不写（V13 报「未识别」）；要加新词先在 overview#451 提。
- `related_works[].title` 不写（V06）：对方题名由 build 取其现行 `title` 回填。

实测正式库（项数）：`contains_text_of` 4,211、`collected_in` 3,374、`related` 1,178、`studies` 339、`part_of` 238、`preceded_by` 26、`derived_from` 9、`same_entry` 8、`adapted_from` 5、`pseudepigraph_of` 4，其余个位数。

---

## 六、`version_graph`

人工绘制的版本传承图配置（正式库 6 条：《金瓶梅》《西遊記》《三國演義》《封神演義》《水滸傳》《紅樓夢》）。网站据它画图；图中的 Book 节点与边来自各 Book 的 `lineage`（build 汇成 `lineage/<work_id>.json`，见 [derived.md](derived.md)），本字段只管分组、着色、假想节点与显示集合。

| 字段 | 类型 | 含义 |
|---|---|---|
| `enabled` | boolean | 是否启用 |
| `title`、`description` | string | 图题、说明（含依据的研究） |
| `layout` | string | 布局方向，实测皆为 `"LR"` |
| `groups` | array<object> | 分组 `[{id, label, color, description?}]`；`color` 为 `#rrggbb` |
| `node_groups` | object | Book id → 组 id |
| `hypothetical_nodes` | array<object> | 假想节点（已佚的祖本等）`[{id, label, year?, year_range?, year_uncertain?, group?, derived_from?, note?}]`；`id` 以 `h_` 起首 |
| `excluded_books`、`excluded_reason` | array<string>、string | 不入图的 Book 及原因 |
| `default_collection` | string | 默认显示集合的键 |
| `collections` | object | 显示集合 `{<键>: {label, description, groups?}}`（实测键：`core`、`all`、`printed`） |
| `core_books`、`core_hypotheticals` | array<string> | 核心模式显示的 Book、假想节点 |

---

## 七、不写在 Work 里的东西

| 东西 | 在哪 |
|---|---|
| 版本列表 | 各 Book 的 `work_id`；产物 `_books`、`_edition_count` |
| 分类 | `classification/<分类法>/members/<节点>.json`；产物 `_classifications` |
| 作者「写了哪些书」 | `authors[].entity_id`；Entity 产物 `_works` |
| 关系的反向一侧、对方题名 | 产物 `_related` |
| 丛编成员列表 | 成员一侧的 `contained_in`；丛编产物 `_members` |
| 升格后的正式 id | `promotions/`；产物与索引里的 `promoted_to` |
| 整理本、辑佚档 | book-text 仓，见 [text-files.md](text-files.md) |
