# 宋精整（period=song）：按先秦标准往下做

2026-12-04 起，「精整·宋」线。标准与流程：guji-agent `plugins/guji-catalog` 的 `guji-catalog-refine`；样板：`.claude/qa/qinhan-jingzheng/`。

## 基线（main，period=song，2026-12-04）

非 article **99,336**（其中单源无 description 的「丙」91,836，按「不给只有版本摘要的 Work 写模板式 description」不做）。
工具：`work_audit.py --period song --exclude-subtype article`。逐条问题 TSV 22.9 万行（不入库）。

| 类 | 条数 | 说明 |
|---|---:|---|
| 甲：无 description、著录≥4 源 | 20 | 批 1 做完 |
| 乙：无 description、著录 2–3 源 | 300 | 批 2 起 |
| 占位：description<30 字 | 410 | 其中 362 条是「《國史經籍志》收錄。」 |
| 过简：30–59 字 | 634 | 多为故宫「本書收入…統一編號」类版本语 |
| 丙：单源无 description | 91,836 | 不做 |

问题码（audit）：D02 1,044；D03 52；D04 2,758（机读样板体）；D06 4；P01 5,799（机械断代）；P04 10；L01 1；R01 1。

## 批 1：甲档 20 条

只据本条 `indexed_by` 各志著录原文；sources 只列实际用到者。明细与落库脚本：`批1-甲档.py`、`apply_batch.py`（`dry`／`apply`）。复扫：20 条红 0。

## 待核（写时顺带发现，未改字段）

见批 1 文件内各条第三项，以及：春秋分記 `d59f2pucu4u8`（L01：标 lost 却挂 4 项国图影像，归佚书线）；章望之集 `d59f2hg9aku8`（R01：related_works 自我引用）。
