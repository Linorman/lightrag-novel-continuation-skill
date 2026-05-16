# Runbook: 一次标准续写

## 用户请求

```text
请续写第48章，接第47章结尾，林照从灰塔密道追查沈珩去向。沈珩不能直接出现，气氛压抑一点。
```

## 执行顺序

1. 用 `prompts/01_brief_parser.md` 解析 brief。
2. 按 `schemas/brief.schema.yaml` 检查 brief。
3. 在 manifest 中定位第47章和第48章；如果没有 manifest，先对清洗原文运行 `scripts/split_novel.py`。
4. 加载 Canon Capsule、相邻章节文本和 canon cards；缺少 capsule 但已有 confirmed cards 时先运行 `scripts/build_context_capsule.py`，缺少 cards 时先运行 `scripts/build_canon_cards.py`，再确认林照、沈珩的 `knows` / `does_not_know` 边界。
5. 按 `schemas/context_capsule.schema.yaml` 检查 capsule，确认它只包含稳定全局信息，不替代当前场景检索。
6. 用 `prompts/02_retrieval_planner.md` 生成检索计划。
7. 按 `schemas/retrieval_plan.schema.yaml` 检查检索计划。
8. 通过 `scripts/lightrag_adapter.py` 调用 LightRAG：
   - `R01_adjacent_plot`：用 `/mixcontext` 检索第47章结尾和直接钩子。
   - `R02_character_states`：用 `/localcontext` 检索林照、沈珩、师父、灰塔。
   - `R03_location_world_rules`：用 `/localcontext` 检索密道、灰塔规则、移动约束。
   - `R04_active_threads`：用 `/globalcontext` 检索内廷泄密和主线伏笔。
   - `R05_style_samples`：用 `/naivecontext` 检索近期侦查场景文风。
   - `R06_negative_constraints`：用 `/mixcontext` 检索禁止出现、禁止揭露、未解谜题。
9. 在 `retrieval_results` 中保留每条归一化结果的 `query_id`、`source_ref`、chunk content 和 `metadata`。
10. 用 `scripts/build_style_profiles.py` 或 `prompts/04_style_profile_builder.md` 构造 Style Profile，并按 `schemas/style_profile.schema.yaml` 检查。
11. 用 `scripts/retrieve_context_pack.py --canon-capsule ...` 或 `prompts/03_context_pack_builder.md` 生成 Canon Context Pack。
12. 按 `schemas/context_pack.schema.yaml` 检查上下文包。
13. 确认 `canon_capsule`、`evidence_ledger`、`style_profile`、人物认知边界和高影响 `context_gaps` 已明确。
14. 若 `readiness.status` 或 `scene_contract_readiness.status` 不是 `ready`，执行定向补充检索或阻塞。
15. 用 `prompts/05_story_blueprint_writer.md` 写 Story Blueprint，确认场景价值转移、节拍、张力曲线、信息释放和保留秘密。
16. 用 `prompts/05_scene_contract_writer.md` 把蓝图转成 Scene Contract。
17. 用 `prompts/06_contract_auditor.md` 审校契约；出现 high 或 medium 问题时先修契约。
18. 用 `prompts/07_scene_writer.md` 写 S01。
19. 先用 `scripts/audit_draft_claims.py` 做确定性事实预审，再用 `prompts/08_claim_auditor.md` 运行 Claim Audit。
20. 用 `prompts/09_continuity_auditor.md` 运行 Continuity Audit。
21. 先用 `scripts/audit_style.py` 做确定性文风预审，再用 `prompts/10_style_auditor.md` 运行 Style Audit。
22. 必要时用 `prompts/11_revision.md` 修订 S01，然后重跑受影响审校。
23. 对每个请求的场景重复蓝图、契约、写作、审校、修订循环，并保存 `scene_<id>_final.md`。
24. 用 `scripts/merge_scenes.py` 合并所有 final scene 文件，生成 `chapter_48_final.md` 或其他总体正文文件。
25. 用户确认后，用 `prompts/12_delta_extractor.md` 提取回写卡片。
26. delta package 进入人工确认队列后，再考虑 LightRAG 入库。

## 预期产物

- `brief.yaml`
- `retrieval_plan.yaml`
- `retrieval_results/*.yaml`
- `canon_capsule.yaml`
- `style_profile.yaml`
- `canon_context_pack.yaml`
- `story_blueprint.yaml`
- `scene_contract.yaml`
- `contract_audit.yaml`
- `scene_S01_draft.md`
- `claim_audit.yaml`
- `continuity_audit.yaml`
- `style_audit.yaml`
- `scene_S01_final.md`
- `scene_S02_final.md`
- `chapter_48_final.md`
- `delta_package.yaml`

## 阻塞示例

- 缺少相邻章节结尾。
- Canon Capsule 缺失，且没有 confirmed canon cards 可构造稳定全局上下文。
- 检索结果对林照入场位置互相矛盾。
- 用户要求沈珩正面出现，但正史要求其缺席。
- 场景需要能力体系规则，但检索不到规则。
- 文风样本不足，无法建立可用的 `style_fingerprint`。
- Story Blueprint 无法在不新增正史的情况下形成明确价值转移或信息释放计划。
- Scene Contract 的信息增量依赖缺失事实或仅有推断支持。
- 草稿引入无法安全回写的高风险事实。
