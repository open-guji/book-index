# 三國精整（period=three-kingdoms）：按先秦標準往下做

2026-12-04 起，並行精整第 2 線。標準與流程見 guji-agent 倉 `plugins/guji-catalog` 的 `guji-catalog-refine`；樣板見 `.claude/qa/qinhan-jingzheng/`。

## 基線（main，period=three-kingdoms，2026-12-04）

非 article 1,492 條（全部 3,132）。`work_audit.py` 逐條問題 4,187 行：D01 無 description 520（紅）、D02 過簡 79、D04 機讀樣板 581、P01 機械推導 period_basis 724、B02 無 Book 且無資源 875（多為佚書）。

分檔（以 description 與著錄源數）：

| 檔 | 條數 |
|---|---:|
| 甲：無 description，著錄≥4 源 | 27（非佛經 4、支謙等譯經 23） |
| 乙：無 description，著錄 2–3 源 | 30 |
| 丙：無 description，單源（不專項做） | 463 |
| 占位：description <30 字 | 44 |
| 過簡：30–59 字 | 35 |

## 批 1（甲檔 27 條）

材料只取本條 `indexed_by`（及 `emendated_by`）所載；明細與落庫見 `批1-甲档.py`、`apply_batch.py`（`dry`／`apply`）。譯經 23 條依「佛經譯本另立判準」：只記譯者、卷數、異名、各錄著錄與同本異譯語、《中國古籍總目》大藏之屬版本，不引庫外大正藏對應。

## 待核（未改字段，寫在各條 ai_note）

| 條 | 疑點 |
|---|---|
| 畫贊 `d59f2qadoow0` | authors 僅漢明帝，實應含曹植；period 由曹植實體傳播，與 authors 不一致 |
| 廣陵列士傳 `d59f2pzkqzuq` | 華隔時代未核，period 由前後條推定 |
| 佛說賴吒和羅經 `d59fy8l0n75s` | 同題疑同書條 d59f2pzrxgjl 已互鏈待考 |
| 佛說三摩竭經 `d59fy8ncasqo`／須摩提女經 `d59fyhlqkidc` | 異名相涉，異譯不併，異同未核 |
| 佛說無量壽經 `d59fydyjrzls` | 與安世高譯本是否分立未核 |

## 檢查器假陽性

D09 把「出」（如「出第三十一卷」）報成繁簡混排（opencc 會把「出」轉「齣」），已記經驗收件箱。
