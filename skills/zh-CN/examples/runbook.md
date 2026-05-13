# Runbook: 一次标准续写

## 用户请求

```text
请续写第48章，接第47章结尾，林照从灰塔密道追查沈珩去向。沈珩不能直接出现，气氛压抑一点。
```

## 执行顺序

1. 用 `prompts/01_brief_parser.md` 解析 brief。
2. 按 `schemas/brief.schema.yaml` 检查 brief。
3. 用 `prompts/02_retrieval_planner.md` 生成检索计划。
4. 按 `schemas/retrieval_plan.schema.yaml` 检查检索计划。
5. 通过 `scripts/lightrag_adapter.py` 调用 LightRAG：
   - `R01_adjacent_plot`：用 `/mixcontext` 检索第47章结尾和直接钩子。
   - `R02_character_states`：用 `/localcontext` 检索林照、沈珩、师父、灰塔。
   - `R03_location_world_rules`：用 `/localcontext` 检索密道、灰塔规则、移动约束。
   - `R04_active_threads`：用 `/globalcontext` 检索内廷泄密和主线伏笔。
   - `R05_style_samples`：用 `/naivecontext` 检索近期侦查场景文风。
   - `R06_negative_constraints`：用 `/mixcontext` 检索禁止出现、禁止揭露、未解谜题。
6. 在 `retrieval_results` 中保留每条归一化结果的 `query_id`、`source_ref` 和 `metadata`。
7. 用 `prompts/03_context_pack_builder.md` 生成 Canon Context Pack。
8. 按 `schemas/context_pack.schema.yaml` 检查上下文包。
9. 若 `readiness.status` 不是 `ready`，执行定向补充检索或阻塞。
10. 用 `prompts/04_outline_writer.md` 生成 3-5 场景大纲。
11. 用 `prompts/05_outline_auditor.md` 审校大纲。
12. 若出现 high 或 medium 问题，先修大纲。
13. 用 `prompts/06_scene_writer.md` 写 S01。
14. 用 `prompts/07_scene_auditor.md` 审校 S01。
15. 必要时用 `prompts/08_revision.md` 修订 S01。
16. 用户确认后，用 `prompts/09_delta_extractor.md` 提取回写卡片。
17. delta package 进入人工确认队列后，再考虑 LightRAG 入库。

## 预期产物

- `brief.yaml`
- `retrieval_plan.yaml`
- `retrieval_results/*.yaml`
- `canon_context_pack.yaml`
- `chapter_outline.yaml`
- `outline_audit.yaml`
- `scene_S01_draft.md`
- `scene_S01_audit.yaml`
- `scene_S01_final.md`
- `delta_package.yaml`

## 阻塞示例

- 缺少相邻章节结尾。
- 检索结果对林照入场位置互相矛盾。
- 用户要求沈珩正面出现，但正史要求其缺席。
- 场景需要能力体系规则，但检索不到规则。
- 草稿引入无法安全回写的高风险事实。
