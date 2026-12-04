# 清·經史 第二輪（作者）：B 作者考證、C 作者 Entity 補充

2026-12-04 起，「精整二輪·清·經史·作者」線。範圍只含任務書 B、C（A 作品去重、D 版本考證由「精整·清·經史」線做）。
分母：period=qing、非 article、indexed_by 任一條 section 以經部／史部開頭的 Work，共 47,656 條；其作者位 52,590 個，涉人物 Entity 35,735 個，無 entity_id 的作者位 1,411 個。

## C-1 無實體作者位補挂（plan_attach.py → apply_attach.py）
口徑沿用 WP-9 書籍層「同名唯一」：作者位原名＝全庫人物 Entity primary_name 恰一人（非墓碑、只認 primary_name 不認別名），作者位 dynasty 與 Entity 朝代相容；
Entity 有實錄 death<1600 而作者位屬清系的剔除；機構名、佚名剔除；作者位 dynasty 與本條 author_info 所載不符者（如《[順治]潁上縣志》徐必達）不挂，列入 attach-hold-非清位.tsv。
結果：挂 343 個作者位（attach-plan.tsv 逐條附 Work、作者位、Entity 朝代／生卒／CBDB、author_info）；每條 Work bump 小版本、ai_note 記一筆。
未挂：無同名人物約 508 位次（多為鄉土志修纂者，須按 U5 口徑另行新建）、同名多人約 161、同名而朝代不容約 125。

## B-2 作者 Entity 订正（fix_entities.py，证据 entity-fix-evidence.tsv）
- 同名异人拆分：明王恕（1416–1508，CBDB 62505）被挂到总目著录「清王恕撰」的 4 部 Work（光绪三十年刻《九蓮山志》、宣统三年铅印《樓山省身錄》、光绪十九／二十一年科举硃卷）；明陳嘉謨（1444–1499）被挂到清抄本《[河北易縣]陳氏宗譜》。按 U5 口径为每部 Work 新建清代同名条（共 5 条），旧条不动。
- dynasty 与 period 自相矛盾：日本×5 按 common.md 域外朝代 period 留空；王琛、劉鐸 period 由 ming 改 qing。
- 不动：跨明清人物（如歸起先、金之俊、徐孚遠、洪承疇等）。旧账有两种口径（熊文舉＝明末清初／qing；徐士俊、鄭敷教、程智＝明），待用户统一后再批量处理。
- 待核（CBDB 生卒在明、总目记清，证据不足未动）：許獬《四書合喙鳴》（光绪九年刻）、劉定之《孝經啓蒙》（稿本）。
## B-3 CBDB 全量核对（unlink_cbdb.py，证据 cbdb-unlink-evidence.tsv）
2026-12-04 用 CBDB 公开 API 取回分母内作者 Entity 的全部 9,611 个 cbdb_id（原始数据 `/mnt/project-files/jingzheng/qing-jingshi-r2/cbdb-raw-20261204.jsonl.gz`，含 BasicInfo／别名／地址／著作）。核对结果：
- 链接来源：auto_v2「name+period」5,972 条最弱；含 work_recall／work／manual 的较可信。「著作题名命中 CBDB PersonTexts」或来源含 work／manual 者 1,276 条为已佐证，其中缺生卒需补者仅 16 条——已佐证链接此前已补过空槽，故本轮不批量补生卒／字号（未佐证的 8,310 条补入会引入约一成错误）。
- 未佐证链接中，CBDB 生卒与本条自身著作最早版本年相斥者 40 条（17 条生于最早版本年之后；23 条卒于最早版本年前逾 120 年），判为误配，解除 cbdb_id（suppressed_fields）。
- 复核方法可复用：误链率估算——有版本年窗口者约 10% 与 CBDB 生卒不相容，窗口宽约 60 年、清代跨 270 年，故随机误链约一半会「碰巧相容」，实际误链率约 20% 量级；对未佐证链接补空槽须另找佐证（著作题名命中、籍贯、同时代人关系）。
## B-1 Work.period 與版本相斥（fix_period_edition.py，證據 period-edition-evidence.tsv）
掃分母內 Work：indexed_by 各條「共 N 個版本」所列版本**全部**為明代刻／抄本（版本題記以「明」起首且去館名後不含「清」），而 period=qing，共 20 條；
按 `edition_bound`（版本之年不早於成書之年）改 period=ming、補 period_upper=ming，period_basis 與 ai_note 記由，**Work.authors 之朝代未動**（總目撰人朝代「清」與版本相斥，待核）。
人工排除 5 條：[江西婺源]清華胡氏統會族譜（胡釴 1712–1775 續修）、《先大夫世培府君殉節述》（弘光元年＝1645，南明）、丁澎《國語》《戰國策》（丁澎 1622–1685，崇禎刻本不應為其撰，待核）、[康熙]解州志（康熙四年重修）；實改 15 條。
## C-2 新建作者 Entity（plan_new.py → ../dedup-u5-author-gap/apply_u5.py）
口徑同 WP-9 書籍層新建（`wp9-quality/author-create/plan_books_new.py`），只把範圍從「書籍層首位作者位」擴到分母內 Work 的任一作者位：
全庫人物／機構 Entity 主名與別名（宽歸一）皆無同名、作者位有 dynasty、非機構／神號／室名別號／缺字名／域外朝代／已撤回名單者，按（名，dynasty）聚類新建；
同名同代多部而含硃卷／譜牒／志書者拆單位建（同 U5）。
結果：新建 72 個人物 Entity（清 71、金 1），掛 77 個作者位；台賬 新建作者/台賬/created.json。
不建（登記於 stats）：機構 168、名字不合（缺字、帶括注等）131、室名別號 10、神號或氏 13、已撤回 22、疑粘連 2、名前帶國別朝代 2。

（重放說明：d59fyns8wdfl《[乾隆]淮安府志》已被 #3242 並入 d59f2msg1l37，該條撤去，新建作者實為 72 個（清 71、金 1），掛 77 個作者位；葉長揚 hixiz58d1q26 不建。）

## C-3 机构作者位新建 collective（plan_org.py → apply_org.py，证据 机构/org-evidence.tsv）
复盘 C-2 之后分母内尚无实体的作者位：带朝代的自然人已建尽（plan_new.py 现无可建），剩下基本是**清末机构名**（清理財政局、諮議局、勸學所、官書局、學堂、鐵路公司、總理各國事務衙門等），此前一律按「机构不建人物」搁置。
按 schema/entity/collective.md 的通用写法（缺 `collective_kind`＝未分，同庫內宗人府舊例）新建 195 個機構條、挂 271 個作者位；Entity 只寫 primary_name、dynasty（清）、dynasty_basis、ai_note，不寫職掌，官署升格（concept／concrete）留待 A12 一類專項。
口径：名含机构词尾、不含缺字（□／⿰／?）、非堂號室名（念典山房、壽思堂等）、非「某氏」、非多机构并列（兵部戶部）；全庫無同名。
疑為同一機構的異名未合併（總理各國事務衙門／總理衙門／總理各國通商事務衙門、玉牒館／宗人府玉牒館、廣智編輯部／廣智書局編輯部、浙江清理財政局／浙江清理財政總局等），待並條時處理。
不建：缺字名 56 組位次、長度不合 11、無機構詞尾 6（多為室名別號、「某氏」、殘名）；已撤回名單（22 位次）照舊不建。
