
## B-1 Work.period 與版本相斥（fix_period_edition.py，證據 period-edition-evidence.tsv）
掃分母內 Work：indexed_by 各條「共 N 個版本」所列版本**全部**為明代刻／抄本（版本題記以「明」起首且去館名後不含「清」），而 period=qing，共 20 條；
按 `edition_bound`（版本之年不早於成書之年）改 period=ming、補 period_upper=ming，period_basis 與 ai_note 記由，**Work.authors 之朝代未動**（總目撰人朝代「清」與版本相斥，待核）。
人工排除 5 條：[江西婺源]清華胡氏統會族譜（胡釴 1712–1775 續修）、《先大夫世培府君殉節述》（弘光元年＝1645，南明）、丁澎《國語》《戰國策》（丁澎 1622–1685，崇禎刻本不應為其撰，待核）、[康熙]解州志（康熙四年重修）；實改 15 條。
