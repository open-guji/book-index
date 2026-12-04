# Work.period 补全（2026-12-04）
工具：scripts/fill_work_period.py（口径见脚本头；本次 TODAY 改 2026-12-04，并加一条：撰人 Entity 无 dynasty 者不取其 period）。
基线：live Work 910,163 中无 period 423,940。其中朝鲜／高丽单篇 34.5 万按 common.md「域外朝代不归入 period 枚举，period 留空」本就应空；无责任者约 3.5 万；录入时有意未写朝代（ai_note「不一致…未寫」）3.4 万。
本次按撰人 Entity period 补 218 条（plan.tsv）；冲突 45 条（period 晚于 period_upper）见 conflicts.tsv，未改。
