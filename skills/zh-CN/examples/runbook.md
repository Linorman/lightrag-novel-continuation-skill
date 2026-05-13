# Runbook: 一次标准续写

## 输入

```text
请续写第48章，接第47章结尾，林照从灰塔密道追查沈珩去向。沈珩不能直接出现，气氛压抑一点。
```

## 执行顺序

1. 用 `prompts/01_brief_parser.md` 解析 brief。
2. 用 `prompts/02_retrieval_planner.md` 生成检索计划。
3. 调用 LightRAG：
   - `/mixcontext` 相邻剧情
   - `/localcontext` 林照、沈珩、师父、灰塔
   - `/globalcontext` 内廷泄密、主线伏笔
   - `/naivecontext` 最近相似侦查场景文风
4. 用 `prompts/03_context_pack_builder.md` 生成 Canon Context Pack。
5. 用 `prompts/04_outline_writer.md` 生成 3–5 场景大纲。
6. 用 `prompts/05_outline_auditor.md` 审校大纲。
7. 用 `prompts/06_scene_writer.md` 写 S01。
8. 用 `prompts/07_scene_auditor.md` 审校 S01。
9. 用 `prompts/08_revision.md` 修订 S01。
10. 用户确认后，用 `prompts/09_delta_extractor.md` 提取回写卡片。

## 产物

- brief.yaml
- retrieval_plan.yaml
- canon_context_pack.yaml
- chapter_outline.yaml
- outline_audit.yaml
- scene_S01_draft.md
- scene_S01_audit.yaml
- scene_S01_final.md
- delta_package.yaml
