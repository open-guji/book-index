# 秦汉精整（period=qin-han）：按先秦标准往下做

2026-12-04 起。标准与流程见 guji-agent 仓 `plugins/guji-catalog` 的 `guji-catalog-refine`；先秦的做法出处：overview `项目进展/古籍目录/进度/先秦收官/`、本仓 `.claude/qa/inbox/先秦-*`。

## 基线（main，period=qin-han，2026-12-04）

口径：`"period": "qin-han"` 的 Work **6,876** 条（09-14 时是 2,535，其后拾补、K3 补志、玉函山房、单篇诗文陆续入库）。其中 `subtype=article` 3,607（出土单篇与单篇诗文，另按「出土单篇」「单篇诗文」口径做，不在本轮），非 article **3,269**。
工具：guji-agent `plugins/guji-catalog/scripts/work_audit.py`；逐条问题表 8,000 余行在项目文件夹 `qinhan/秦汉基线-逐条问题-20261204.tsv`（不入库）。

非 article 3,269 条：无 description 2,144；description 不足 60 字 443；机械推导的 period_basis 1,691；无 Book 996（佚书为主，正常）。著录源数分布：≥2 源 1,148、≥4 源 503（其中 156 条无 description）。

## 本批（批 1）：非佛经、著录≥4 源而无 description，共 63 条

- 每条 description 只据本条 `indexed_by` 里各志著录原文与辑佚著录写成（经学注疏佚书、京房易占、仲景医书、汉志辑本诸子、玉函山房辑本等），**未引库外材料**；sources 只列实际用到的志书。
- 明细：`批1-description.jsonl`（含待核说明）；落库脚本 `apply_batch.py`（`dry`／`apply`，补 description、bump revision、ai_note 记一笔）。
- 复扫：63 条 `work_audit.py` 红 0（D 类问题清零）。
- **没做**：`d59fy10tpji8` 劉向說苑（疑与已有《說苑》`d59f1iqmwhz4` 重条，G 道自动录入留下的「存疑未并」，应先并条再说）。

## 待核（写 description 时顺带发现，未改字段）

| 条 | 疑点 |
|---|---|
| 易決 `d59f24lnaayr` | 撰人许峻，实体写「東漢方士」，period 由此传播；《隋志》所注梁代别本与其时代是否相合未核 |
| 老子五禽六氣訣 `d59f2q99qayp` | 旧题华佗，著录最早《崇文總目》，宜核是否託名 |
| 春秋穀梁傳注 `d59f24mjqzgl` | 段肅：《補後漢書藝文志》作弘農人、功曹史，《補晉書藝文志》推為晉人，时代二说 |
| 三輔舊事 `d59f24lnws1s` | 韦氏，period 仅由「所著录志书唯一」推出 |
| 禮記義記 `d59f2pumihhe` | 鄭小同是郑玄之孙，卒于曹魏，period 宜核（可能应为 three-kingdoms） |
| 養羊法 `d59f24map3pi` | authors 含清人辑者，与「辑本独立 Work＋derived_from」（12-01 定）的建模不一致，归佚书辑佚线 |
| 春秋緯 `d59f24louhok` | 宋均注为三国魏人，period 取緯篇原典之代（已有裁定），不动 |

## 后续队列（各为一条线，判准同批 1，另有佛经判准）

| 队列 | 内容 | 条数 |
|---|---|---:|
| B1 | 后汉译经（安世高、支娄迦谶、支曜、康孟详等）无 description，著录≥4 源 | 92 |
| B2 | 非佛经、无 description、著录 2–3 源 | 345 |
| B3 | description 是占位语（「已亡佚。」「《某志》收錄。」） | 186 |
| B4 | description 过简、无 sources、繁简混排或超长 | 124 |

佛经译本判准要另立：一名数译不可并（坑 45）、失译与撰译者的断代、大正藏对应与存佚；写之前先读 PITFALLS 的佛典各条。
