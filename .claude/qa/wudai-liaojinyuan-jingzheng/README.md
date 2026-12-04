# 五代·辽金元精整（period=five-dynasties＋liao-jin-yuan）

2026-12-04 起，按 guji-agent `plugins/guji-catalog/skills/guji-catalog-refine` 做。样板：秦汉批 1（`.claude/qa/qinhan-jingzheng/`）。

## 基线（main，2026-12-04）

口径：`period` 为 `five-dynasties`（3,494）或 `liao-jin-yuan`（38,903），排除 `subtype=article`；再按 `subtype` 分：单篇诗词曲赋（poem／ci／fu／qu／chapter，共约 2.6 万）走单篇诗文口径，不在本线；**书籍层（subtype 空）6,689 条**才是本线分母。

书籍层分档（著录源数＝`indexed_by` 条数）：

| 档 | 条件 | 条数 |
|---|---|---:|
| 甲 | 无 description，著录≥4 源 | 37 |
| 乙 | 无 description，著录 2–3 源 | 311 |
| 占位 | description 不足 30 字（含无 description 以外者） | 102（含单源） |
| 过简 | description 30–59 字 | 447（含单源） |

问题码基线（`work_audit.py`，含单篇）：五代 1,568 条中红 1,292／黄 253；辽金元 31,221 条中红 26,710／黄 4,411。红类几乎全是 D01（无 description），而其中绝大多数是单源著录。

## 批 1（本 PR）：甲档 21 条

- 只据本条 `indexed_by` 里各志（《崇文总目》《宋史藝文志》《千頃堂書目》《補遼金元藝文志》《元史藝文志》《四庫全書總目》《直齋》等）著录原文及《中國古籍總目》的部类、版本信息写成；**未引库外材料**。
- 余下甲档 16 条（许衡诸小种、湯垕《畫論》、杂剧数种、《松雪齋詞》等）indexed_by 里只有《中國古籍總目》的「共 N 個版本」摘要，按「不给只有版本摘要的 Work 写模板式 description」不写，列在 `队列A余-…tsv`。
- 复扫：21 条 `work_audit.py` 红 0（D 类清零）。
- 待核（写时发现，未改字段）：写在每条 `ai_note` 末尾，共 11 条，主要是：撰人朝代与成书朝代是否一致（《西臺慟哭記注》注者为清人、《樂府指迷》撰人宋元之间、《金蓮正宗記》金元之间）、撰人用字不一（《直說通畧》鄭鎮孫／滁孫）、authors 里并列了合刻或校补者（《杏庭摘藳》阮閱、《新編四元玉鑑》羅士琳）。

## 后续队列

见同目录 `队列*.tsv`（均只含书籍层，不含单篇）：A 余 16、B 乙档 311、C 占位 102、D 过简 447。后续批次只做「有材料」者。

落库脚本 `apply_batch.py`：`python3 apply_batch.py dry|apply 批N.py`。
