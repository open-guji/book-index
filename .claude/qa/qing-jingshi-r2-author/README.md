# 清·經史 第二輪（作者）：B 作者考證、C 作者 Entity 補充

2026-12-04 起，「精整二輪·清·經史·作者」線。範圍只含任務書 B、C（A 作品去重、D 版本考證由「精整·清·經史」線做）。
分母：period=qing、非 article、indexed_by 任一條 section 以經部／史部開頭的 Work，共 47,656 條；其作者位 52,590 個，涉人物 Entity 35,735 個，無 entity_id 的作者位 1,411 個。

## C-2 新建作者 Entity（plan_new.py → ../dedup-u5-author-gap/apply_u5.py）
口徑同 WP-9 書籍層新建（`wp9-quality/author-create/plan_books_new.py`），只把範圍從「書籍層首位作者位」擴到分母內 Work 的任一作者位：
全庫人物／機構 Entity 主名與別名（宽歸一）皆無同名、作者位有 dynasty、非機構／神號／室名別號／缺字名／域外朝代／已撤回名單者，按（名，dynasty）聚類新建；
同名同代多部而含硃卷／譜牒／志書者拆單位建（同 U5）。
結果：新建 73 個人物 Entity（清 72、金 1），掛 78 個作者位；台賬 新建作者/台賬/created.json。
不建（登記於 stats）：機構 168、名字不合（缺字、帶括注等）131、室名別號 10、神號或氏 13、已撤回 22、疑粘連 2、名前帶國別朝代 2。
