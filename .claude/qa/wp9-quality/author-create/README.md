# WP-9 作者实体新建（书籍层）
plan_books_new.py 出 plan.json → ../../dedup-u5-author-gap/apply_u5.py 写库（车道 u5作者）。
范围：书籍层 Work（subtype 空）首位作者无 entity_id，全库 Entity 主名／别名（宽归一）无同名，作者位有 dynasty 者；按（名，dynasty）聚类。
不建：机构、神号、室名别号尊称、缺字名、域外朝代（日本等，另作专项）、作者位无 dynasty（754，太薄）、已撤回名单。
结果：新建 176 人，挂 209 个作者位；台账/created.json。

## 无朝代作者（用户 12-04 定「建」）
plan_books_new.py --nodyn：作者位无 dynasty 者按名聚类新建（过滤同上，另不建失譯），不记 dynasty。结果见 台账-无朝代/created.json。
