# 清·集部（及叢書部）精整（period=qing）

2026-12-04 起。標準與流程見 guji-agent `plugins/guji-catalog` 的 `guji-catalog-refine`；總負責線程匯總見 `/mnt/project-files/jingzheng/`。

## 分母（口徑）

`period=qing`、非 `subtype=article`，且 `indexed_by[].section` 任一以 集部／叢書部 開頭、**無** 經部／史部／子部 開頭者：**34,616** 條。
注意：叢書部下的「獨撰類」多為經史子書（如《易酌》、《仲氏易》），因總目只掛叢書部而歸入本線；清經史、清子線只取 section 為經史子者。

基線（work_audit）：無 description 31,320；機讀樣板體 2,477；少於 60 字約 400；其中**有《四庫總目》提要實文**而缺／樣板／過簡者 **529**，其餘絕大多數僅有《中國古籍總目》版本摘要或《清史稿藝文志》一行著錄，按口徑不寫。

## 批 1（本 PR）：據《四庫總目》提要改寫，79 條

`批1a/b/c.py`（B 清單）＋ `apply_batch.py`（dry／apply；只覆蓋「無／樣板體／<60 字」，原文逐字入 ai_note）。複掃紅 0；`check_quotes` 0 處對不上。

## 批 2：同法再改寫 84 條（批2a/b/c.py）
複掃紅 0；check_quotes 1 處為異體字（復／複）。

## 撤回機讀樣板（PR 另開）
`retract_boiler.py`：分母內 description 為「見著錄於《X》。其著錄之文…」純拼裝句式者撤回 2,193 條（清單 `撤回樣板體清單.tsv`，原文逐字入 ai_note）；含佚文／亡佚／按語／注釋／經注之屬等實質句者保留 136 條。撤回後該條無 description（D01 為既定常態，不算缺陷）。

## 批 3：同法再改寫 77 條（批3a/b/c.py）
複掃紅 0。提要過短（<約 75 字，無可寫的實質事實）的 5 條不寫，入隊列：d59f2mja3qwx 瞿山詩略、d59f2mjcln9c 澹餘軒集、d59f2mjf3jls 會侯文鈔、d59f2mjppm2p 懷葛堂文集、d59f2mkyz0u9 寵壽堂詩集。

## 批 4：同法再改寫 77 條（批4a/b/c.py）
複掃紅 0；check_quotes 1 處為異體字（於／于）。提要過簡（約 <75 字且無可寫實質事實）者不寫，留隊列。

## period 疑誤
證據確鑿者改正 1 條（`fix_period.py`）：d59fyzmsop34 春浮園詩集 qing→ming（撰人蕭士瑋為明，總目 section 為明代，同叢書子目皆 ming）。其餘 35 條證據不足（明清之際撰人、總目與四庫著錄朝代不一、編者代撰人等），列於 `待核-period疑誤.tsv`，不動。另：d59fywb93vuo 澄懷園語（張廷玉）撰人實體朝代誤作明而 period=qing 正確，實體錯留第二輪作者考證線。

## 隊列
- 餘約 210 條有四庫提要者（`id` 升序自第 342 條起；cands 為 id 升序的「有四庫提要且 description 缺／樣板／<60 字」清單）。
- 機讀樣板體無材料者撤回：另開 PR 附清單。
