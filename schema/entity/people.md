# people（人物）

总览与子类型索引见 [../entity.md](../entity.md)。

## 真实示例

下列路径都是本仓真实文件（`tests/test_entity_examples.py` 逐条核实存在）。

| 示例 | 源档 | 演示什么 |
|---|---|---|
| 蘇軾 `hixhd2h9bdqq` | [Entity/d/q/q/hixhd2h9bdqq-蘇軾.json](../../Entity/d/q/q/hixhd2h9bdqq-蘇軾.json) | 字、号等 `alt_names`、`external_ids`（CBDB／Wikidata 等）、籍贯、`dates` 的完整典型人物条 |
| 張金瀾 `hixhd2h9bqib` | [Entity/q/i/b/hixhd2h9bqib-張金瀾.json](../../Entity/q/i/b/hixhd2h9bqib-張金瀾.json) | `native_place_entity_id` 指向 place 条（山陰縣 `hixi5xctqcxs`）的籍贯写法 |

通用字段全部可用（见[通用字段](_common.md)）。people 实际用到的字段一览（每行的完整取值、统计数见[通用字段](_common.md)对应行；`people` 没有专属于它的子类型字段，下面都是[通用字段](_common.md)里的通用字段）：

| 字段 | 类型 | 必填 | 含义 | 例 |
|---|---|---|---|---|
| `primary_name` | string | **必填** | 最通行的名字 | `"蘇軾"` |
| `alt_names[]` | array<AltName> | 可选 | 字、号、谥号、别名等，类型枚举见[alt_names 类型枚举](_alt-names.md#alt_namestype-枚举27-值) | `[{"name":"子瞻","type":"字"}]` |
| `dynasty`、`dynasty_basis` | string | 可选 | 所属朝代（规范名）及依据 | `"北宋"` |
| `period`、`period_basis` | string | 可选 | 时代轴 slug 及依据 | `"song"` |
| `dates` | object | 可选 | 生卒或活动年，键见[dates 按子类型放行](_dates-external-ids.md#dates-按子类型放行) | `{"birth":1036,"death":1101,"basis":"cbdb"}` |
| `native_place`、`native_place_basis` | string | 可选 | 籍贯（文本）及依据 | `"眉山"` |
| `native_place_entity_id` | string | 可选 | 籍贯对应的 place 条 id | `"hixi5xhv38jl"` |
| `title_or_office` | string | 可选 | 著录所见官职 | `"散騎常侍"` |
| `name_basis` | string | 可选 | 名字依据（正名经过） | |
| `external_ids` | object | 可选 | CBDB、Wikidata、VIAF，子键见[external_ids 子键](_dates-external-ids.md#external_ids-子键) | `{"cbdb_id":3767,"wikidata_id":"Q36020"}` |
| `description` | Description | 可选 | 介绍与出处（`sources`） | |
| `merged_into`／`merged_basis` | string／object | 墓碑 | 并条账，只在墓碑上，见下 | |
| `relations[]` | array<PersonRelation> | 可选 | 亲属／师承关系（2026-11-02 新增，见下） | `[{"type":"父","entity_id":"hixhd2h9bf1f"}]` |
| `offices[]` | array<PersonOffice> | 可选 | 任官记录（2026-11-12 新增，见下） | `[{"office_id":"hixi…","text":"知揚州","sources":[…]}]` |
| `places[]` | array<PersonPlace> | 可选 | 生／卒／葬／居／寓／祖籍地记录（2026-12-06 新增，见下） | `[{"role":"卒","place_id":"hixi…","text":"卒於杭州","sources":[…]}]` |
| `suppressed_fields` | array<string> | 可选 | 人工确认 CBDB 值有误而清空的字段名 | `["cbdb_id"]` |
| `todo`、`ai_note` | array／string | 可选 | 待办、备注 | |
| `revision`、`revised_at` | string | 见[通用字段](_common.md) | 版本与改动时间 | `"1.1.0"` |

people 特有的规矩：

- 名下作品不写，build 生成 `_works`；朝代名由 build 解析为 `_dynasty_id`（规范名唯一命中且不歧义）或 `_dynasty_candidates`（歧义名的候选 id），见 [derived.md](../derived.md)。
- **`suppressed_fields`**（2026-09-26 用户裁，甲案）：人工核过、确认 CBDB 该字段之值有误而清空的，把字段名列进 `suppressed_fields`；补空槽的 enrich 脚本（`cbdb-sync/apply_enrich.py`）逢清单里的字段即绕开，不再拿 CBDB 之值回填。原行为只认「字段现在是否空」，人清空一次、下一轮 enrich 就自动填回去，俞安期、謝顯两例皆如此每跑一次就再犯一次。**只影响列名的字段**，其余空槽仍照常补。
- 并条：被并方只留 stub（墓碑）并写 `merged_into` 与 `merged_basis`（`{rule, at, by, why}`），**并条时不删档**（墓碑会在合并稳定后被定期整体清理，见 [common.md〈并条账〉](../common.md#七并条账)）（2026-10-09 目录经理定，overview#409；`.claude/qa/entity_merge.py` 已改为写墓碑）。网站按被并方记录的 `merged_into` 308 跳到留存方；build 现仍把墓碑列入 `index/`。留存方的 `merged_in[]`／`merge_history[]` 已于 2026-11-03 删除，旧账在 `.claude/qa/purge-tombstones/ledger/history-20261103.tsv`。
- **`relations[]`**（2026-11-02 新增，可选，仅 people）：记本条与另一 people 条的亲属、师承关系，也是区分同名人物的佐证。每项 `{type, entity_id, basis?, sources?[]}`：
  - `type` 是「**本条是对方的什么**」，枚举 12 值：`父`、`子`、`祖`（祖父）、`孫`、`曾祖`、`曾孫`、`兄`、`弟`、`叔伯`（父之兄弟）、`姪`、`師`、`弟子`（含门人、受业）。例：方中履条写 `{"type":"子","entity_id":<方以智>}`，意为「方中履是方以智的子」。
  - `entity_id` 指向另一 people 条（不得指自己、不得指墓碑）；**双向对称写入**：甲条有 `{子, 乙}`，则乙条必有 `{父, 甲}`（逆称：父↔子、祖↔孙、曾祖↔曾孙、兄↔弟、叔伯↔姪、師↔弟子）。不写姻亲（妻、婿、岳父等）与姐妹，需要时另议。
  - `basis` 一句话写依据（如「《明史》卷二百五十五本传：子某，自有传」）；`sources[]` 用通用 Source 形状（`name`、`type`、`details`）。**`sources` 必填**，指到我们已整理的具体文本（书名＋卷／篇＋原句片段，如 `{"name":"明史","type":"text","details":"列傳〈方孝孺〉：父克勤，洪武中循吏"}`）；**关系只录库内已整理文本里明载者，不从 CBDB 等外部库导入**（2026-11-02 用户定）。
  - **只连双方都能唯一确定的**：两端都已是库内唯一的人物条，且依据能指到具体文本；同名拿不准的不连，列清单待裁。检查脚本 `.claude/qa/check_relations.py`（对称、目标存在且未被并、逆称一致）。
- **`offices[]`**（2026-11-12 新增，可选，仅 people；方案见 ai-team `domain/专名/规划/任官关系-统一方案-2026-11-12.md`，A11／A33／A42 评审）：古籍传记明文所载的任官记录，一项一任，**按传文先后排列，不重排**。每项：
  - `office_id`（必填）：office 条，朝代条优先；`text`（必填）：原文写法，如「知揚州」「累遷吏部尚書」里的「吏部尚書」。
  - `kind`（可选）：**只记任命方式**，枚举 `兼`／`權`／`試`／`判`／`守`／`行`／`知`／`充`／`檢校`，缺省＝正任。官名本身已含「知」「判」（官职库有「知州」条）就挂那条、不写 kind；只有库里没有对应「知某」条、只能挂被差遣的本官时才写 `kind:"知"`。`充`＝差遣（充纂修官等）。`檢校`＝带衔「檢校X」（唐宋至明史书常见，多为虚衔加官）：库有「檢校X」专条（如檢校太師）就挂专条、不写 kind；没有就挂基官 X 并写 `kind:"檢校"`，`text` 保留「檢校」原文。爵位、散階、勳官不靠 kind 区分，看 office 条的 `office_class`。
  - `posthumous: true`：赠官、追封；`declined: true`：除授未就。两者只写 `true`，不写 `false`。
  - `place_id`：所任地方（place 朝代条）；`institution_id`：所属官署，office 条已有相同 `institution_ref` 时不写（F02 报 WARN）。
  - `start`／`end`：任职年（整数，项上直接写，不嵌 `dates`）；`date_text`：原文纪年（如「熙寧元年」）；`basis`：只在年份是推断出来的时候写。
  - `sources`（必填，≥1）：引文对象 `Citation`（`{title, source_bid?, details?, url?}`），与 `description.sources` 同形，指到原句；同一人同一官多个来源合成一项、多列 sources。
  - **只录古籍明文，不从 CBDB 等外部库取**；自动抽取的候选（点校专名号共现等）不写源档，人审或双来源印证后再写。`title_or_office` 照留，不从 offices 反推，也不反向生成。
  - 反向（某官历任者、某地历任长官）由 build 派生，源档不存。校验 F01–F07 见 [_checks.md](_checks.md)。

- **`places[]`**（2026-12-06 新增，可选，仅 people；草案 ai-team `domain/专名/规划/地名关联-schema草案-2026-12-06.md`，A11／GM3／Web 无异议）：古籍文本明载的生、卒、葬、居、寓、祖籍之地，一项一地。每项：
  - `role`（必填）：`生`｜`卒`｜`葬`｜`居`｜`寓`｜`祖籍`。籍贯仍写 `native_place_entity_id`，不重复写进 places；`祖籍`只用于传文明言「祖籍某地」而与籍贯不同时。
  - `place_id`（必填）：place 条，朝代条优先（人物所在朝代的朝代条），须存在、未并未退役。
  - `text`：原文写法（如「卒於杭州」）；`year`：整数年；`date_text`：原文纪年；`basis`：只在年份或地点是推断时写。
  - `sources`（必填，≥1）：引文对象 `Citation`，指到原句。**只录库内已整理文本明载者，不从 CBDB 等外部库取**（同 relations／offices 口径）。
  - 反向（某地生／卒／葬了哪些人）由 build 派生（`_people_by_place`，按 role 分组），源档不存。校验 L01–L05 见 [_checks.md](_checks.md)。

例（正式库，馬令 `hixhd2h9bv8d`，节录）：

```json
{
  "schema_version": 1,
  "id": "hixhd2h9bv8d",
  "type": "entity",
  "subtype": "people",
  "primary_name": "馬令",
  "external_ids": {},
  "period": "song",
  "revision": "1.1.0",
  "revised_at": "2026-10-07",
  "dynasty": "宋",
  "dynasty_basis": "中國古籍總目（上圖聯合目錄）責任者著錄「宋」；P4b 批3c 目錄經理裁定（2026-10-07）",
  "suppressed_fields": [
    "cbdb_id"
  ]
}
```

正式库蘇軾 `hixhd2h9bdqq` 是带 CBDB／Wikidata／VIAF 与 `dates` 的完整例：`external_ids` 为 `{"cbdb_id": 3767, "wikidata_id": "Q36020", "viaf_id": "96591338"}`，`dates` 为 `{"birth": 1036, "death": 1101, "floruit": null, "basis": "現行字段"}`，`description.sources` 为 `[{"name": "中國古籍總目", "type": "url", "details": "http://data.library.sh.cn/entity/person/fia6wo2nwkdcrjll"}]`。

## 校验码

people 无专名子类型码；`native_place_entity_id` 由 check_v2 的 N01–N03 查（见 [通用字段](_common.md)），`dates`／`external_ids` 形状由 verify 查（见 [dates 与 external_ids](_dates-external-ids.md)）。

另适用全 Entity 通用码 E1、A1、O12（专名子类型）与 V01／V11／V15／V16，见 [校验码总表](_checks.md)。
