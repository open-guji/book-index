# 民国第二轮·作者 Entity 补充（Wikidata）

- 脚本：`r2_entity_wikidata.py dry|apply`；清单：`r2-entity-wikidata计划.tsv`（81 位：50 位补生卒＋wikidata_id＋cbdb_id，31 位只补生卒）。
- 原始数据先存后解析：Wikidata 响应存项目文件夹 `jingzheng/minguo-r2/raw`、`raw-cand`。
- 取用条件：唯一人物候选；名字与 Entity 主名一致；最早版本年距生年 12–90 年、卒后 40 年内；名下 Work 无清以前者；与库内已有生卒、cbdb_id 冲突或版本年相距过远的 9 位不写。
- 只补缺，不覆盖已有值；dates.basis 记 Wikidata Q 号；cbdb_id 来自 Wikidata P497，`external_ids_meta.cbdb_match=manual`。
