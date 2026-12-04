# L4 目录书拆分（志书 → indexed_by）

把 book-text 里已有转录的目录书拆成条目，匹配到库内 Work，写 `indexed_by`（只写 Work 侧，不写 book-text、不新建 Work）。

- 用法：`python3 split.py junzhai|suichu|wenyuan [--apply]`（先不加 `--apply` 乾跑，台账落到 `$SC/<书>-ledger.tsv`）；`audit.py <书> <A|B|C|N> <n>` 随机抽样看匹配对不对。
- 前置：`$SC/idx.pkl`（全库 Work 题名／作者／时代索引，脚本见 PR 说明，约 40 秒生成）；book-text 稀疏检出 `Work/**`。
- 分档：A 作者吻合且朝代不晚于志书；B 无撰人时，题名全库唯一、≥4 字、已有≥2 处别的著录、朝代已知且不晚于志书；C 题名同但撰人不合或候选多（不写，进人核清单）；N 无同题（新建候选，不写）。
- 保序、幂等（同 source+title_info 已有不重写）；保持原文件缩进，只增不改。
- 新增一本目录书：在 `BOOKS` 加一行，写一个 `parse_<书>`（条目 = 类目、题名、卷数、提要、撰人原文）。

## 佛典四录（2026-12-04 重建）
- `build_idx.py <book-index 根> <idx.pkl 路径>`：生成 `$SC/idx.pkl`（约 40 秒，跳过墓碑）。
- `cbeta_split.py <2145|2149|2154|2034> [--apply]`：出三藏記集、大唐內典錄、開元釋教錄、歷代三寶紀。CBETA `T/T55`、`T/T49` 稀疏检出，`CB` 指 T55 目录（T2034 自动找 `../T49`）。
- 译者由 `jl_byline` 就近回挂：「右／已上 N 部」限定回挂题名数，无标记只挂最近 1 条，失译清空待挂。A 档要求译者名与 Work 作者最长公共子串≥3 字（2 字名须全名）且全库候选唯一；无译者不写。
- 写入时 `revision` 次版本 +1、`revised_at` 刷新；按 source_bid＋title_info 幂等。
