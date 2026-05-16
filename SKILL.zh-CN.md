---
name: lightrag-novel-continuation
description: 基于已有 LightRAG 知识库续写、扩写、修订、审校和维护长篇系列小说。适用于正史安全续写、章节或场景规划、Scene Contract、事实主张审校、连续性审校、Style Profile 文风保持、伏笔控制，以及从已确认正文中提取可回写 LightRAG 的 delta cards。
---

# LightRAG 长篇小说续写

这是仓库根目录的中文 Skill 入口，用于基于已有 LightRAG 知识库续写长篇小说，同时保护正史、时间线、人物状态、世界规则、叙事声音和伏笔安排。

这是正史安全 workflow，不是直接写作 prompt。把 LightRAG 当作证据层之一，把 chapter manifest、canon cards、Style Profile 和 Scene Contract 当作正文写作的硬边界。

## 资源地图

只加载当前步骤需要的资源。

- `skills/zh-CN/config/defaults.yaml`：检索、写作、审校和修订默认参数。
- `scripts/lightrag_adapter.py`：可复用 Python adapter，支持 LightRAG Core、HTTP API、复制粘贴的 chat/context 结果归一化。
- `skills/zh-CN/prompts/00_context_capsule_builder.md`：把稳定、全局、高频使用的正史信息压缩为每次创作固定带入的 Canon Capsule。
- `skills/zh-CN/prompts/01_brief_parser.md`：把用户请求解析为结构化 brief。
- `skills/zh-CN/prompts/02_retrieval_planner.md`：生成多路 LightRAG 检索计划。
- `skills/zh-CN/prompts/03_context_pack_builder.md`：把 manifest、canon cards、Style Profile、检索结果和用户 brief 合成为 Canon Context Pack。
- `skills/zh-CN/prompts/04_style_profile_builder.md`：基于相邻或同类样本构造按场景类型区分的 Style Profile。
- `skills/zh-CN/prompts/05_story_blueprint_writer.md`：在 Scene Contract 前设计受证据约束的场景节拍、价值转移、信息释放和节奏计划。
- `skills/zh-CN/prompts/05_scene_contract_writer.md`：生成有边界的 Scene Contract。
- `skills/zh-CN/prompts/06_contract_auditor.md`：在写正文前审校 Scene Contract。
- `skills/zh-CN/prompts/07_scene_writer.md`：在契约内写一个已批准场景。
- `skills/zh-CN/prompts/08_claim_auditor.md`：只审校事实主张。
- `skills/zh-CN/prompts/09_continuity_auditor.md`：审校时间线、状态、认知、因果链和活跃线索连续性。
- `skills/zh-CN/prompts/10_style_auditor.md`：只对照 Style Profile 审校文风。
- `skills/zh-CN/prompts/11_revision.md`：只修订审校指出的问题，不新增事实。
- `skills/zh-CN/prompts/12_delta_extractor.md`：从用户已确认正文中提取供人工确认回写的 delta cards。
- `skills/zh-CN/schemas/manifest.schema.yaml`、`skills/zh-CN/schemas/context_capsule.schema.yaml`、`skills/zh-CN/schemas/canon_card.schema.yaml`、`skills/zh-CN/schemas/style_profile.schema.yaml`、`skills/zh-CN/schemas/context_pack.schema.yaml`、`skills/zh-CN/schemas/story_blueprint.schema.yaml`、`skills/zh-CN/schemas/scene_contract.schema.yaml`、`skills/zh-CN/schemas/claim_audit.schema.yaml`、`skills/zh-CN/schemas/continuity_audit.schema.yaml`、`skills/zh-CN/schemas/style_audit.schema.yaml`、`skills/zh-CN/schemas/delta_package.schema.yaml`：进入下一步前检查产物结构。
- `skills/zh-CN/examples/lightrag_adapter_contract.md`：项目没有 adapter 约定时读取。
- `skills/zh-CN/examples/runbook.md`：需要端到端示例时读取。

## 工具脚本

在让模型手工推断结构前，优先使用 bundled scripts 完成确定性的准备和审校。

- `scripts/split_novel.py`：把清洗后的原文切分为 `manifest.yaml` 和 `chapters/*.md`，保留稳定行号引用。
- `scripts/build_canon_cards.py`：从切分章节生成证据安全的 draft canon cards；事实经人工或模型抽取确认前仍是 `draft`。
- `scripts/build_context_capsule.py`：从已确认 canon cards 生成短小、可复用、每次创作固定带入的 Canon Capsule。
- `scripts/build_style_profiles.py`：从相邻或同类章节样本生成按场景类型区分的 Style Profile。
- `scripts/retrieve_context_pack.py`：合并 brief、manifest、canon cards、Style Profile 和归一化检索结果，生成 Canon Context Pack。
- `scripts/audit_draft_claims.py`：在模型 Claim Audit 前或同时，确定性检查高风险事实主张和创作预算越界。
- `scripts/audit_style.py`：在模型 Style Audit 前或同时，确定性检查禁用词、POV 和类型文腔漂移。
- `scripts/merge_scenes.py`：把已通过审校的分场景最终正文合并为完整章节/文章正文。
- `scripts/lightrag_adapter.py`：归一化 LightRAG Core、HTTP 或复制的 `/mixcontext` 结果。

## 工作模式

| 用户请求 | 必要流程 |
|---|---|
| 续写章节或写下一场景 | Brief -> 定位续写点 -> 加载 Canon Capsule + manifest/cards -> Style Profile -> 检索计划 -> 检索 -> Canon Context Pack -> Story Blueprint -> Scene Contract -> 契约审校 -> 场景草稿 -> Claim Audit -> Continuity Audit -> Style Audit -> 定向修订 |
| 只要场景方案 | Brief -> 定位续写点 -> 加载 Canon Capsule + manifest/cards -> Style Profile -> 检索 -> Canon Context Pack -> Story Blueprint -> Scene Contract -> 契约审校 |
| 审校已有草稿 | Brief -> 围绕草稿查证据 -> Canon Context Pack -> Claim Audit -> Continuity Audit -> Style Audit |
| 修订已有草稿 | 先审校，除非用户已提供有效的事实、连续性和文风审校 -> 定向修订 -> 重跑受影响审校 |
| 提取 LightRAG 回写卡片 | 只使用用户已确认正文 -> delta extractor -> 人工确认队列 |
| 用户要求快速一次性草稿 | 仍应内部定位上下文并构造精简 Context Pack；输出标记为 draft，不视为正史安全续写 |

## 硬门禁

所有门禁通过前，不要写正史安全正文：定位续写点、加载或构造 Canon Capsule、加载相邻章节或 canon cards、明确主要人物状态和认知边界、构造匹配场景类型的 Style Profile、Canon Context Pack ready、Story Blueprint 明确节拍和信息释放、Scene Contract 无高风险缺证据项、Contract Audit 通过、正文通过 Claim/Continuity/Style 三类审校。

## 标准流程

1. 使用 `skills/zh-CN/prompts/01_brief_parser.md`，并按 `skills/zh-CN/schemas/brief.schema.yaml` 检查。
2. 在 manifest 或用户提供的原文上下文中定位续写点；如果只有清洗文本，先运行 `scripts/split_novel.py`。
3. 加载 Canon Capsule、相邻章节文本和 canon cards；缺少 capsule 但已有 confirmed cards 时先运行 `scripts/build_context_capsule.py`；缺少 cards 时先运行 `scripts/build_canon_cards.py`，再按对应 schema 检查。
4. 使用 `skills/zh-CN/prompts/02_retrieval_planner.md`；用 `scripts/lightrag_adapter.py` 归一化检索结果。
5. 使用 `scripts/build_style_profiles.py` 或 `skills/zh-CN/prompts/04_style_profile_builder.md`；按 `skills/zh-CN/schemas/style_profile.schema.yaml` 检查。
6. 使用 `scripts/retrieve_context_pack.py` 或 `skills/zh-CN/prompts/03_context_pack_builder.md`；按 `skills/zh-CN/schemas/context_pack.schema.yaml` 检查。
7. 使用 `skills/zh-CN/prompts/05_story_blueprint_writer.md`；按 `skills/zh-CN/schemas/story_blueprint.schema.yaml` 检查。
8. 使用 `skills/zh-CN/prompts/05_scene_contract_writer.md`，再用 `skills/zh-CN/prompts/06_contract_auditor.md`；按 `skills/zh-CN/schemas/scene_contract.schema.yaml` 检查。
9. 使用 `skills/zh-CN/prompts/07_scene_writer.md` 只写指定场景。
10. 运行 `scripts/audit_draft_claims.py`、`skills/zh-CN/prompts/08_claim_auditor.md`、`skills/zh-CN/prompts/09_continuity_auditor.md`、`scripts/audit_style.py`、`skills/zh-CN/prompts/10_style_auditor.md`。
11. 使用 `skills/zh-CN/prompts/11_revision.md` 做定向修订，修订后重跑受影响审校。
12. 每个已批准场景都保存为独立 final scene 文件，然后运行 `scripts/merge_scenes.py` 生成总体章节/文章正文，例如 `chapter_048_final.md`。
13. 只有用户确认正文后，才使用 `skills/zh-CN/prompts/12_delta_extractor.md`，并按 `skills/zh-CN/schemas/delta_package.schema.yaml` 检查。

## 检索与输出

HTTP adapter 应发送 `only_need_context: true` 和 `include_chunk_content: true`。LightRAG 未返回 chunks 且 canon cards 不能替代证据时，阻塞写作或继续定向检索。

正文只输出正文；规划和审校默认输出结构化 YAML。多场景任务必须同时交付分场景最终正文和由 `scripts/merge_scenes.py` 生成的总体正文。Delta cards 必须保持 `canon_status: pending_human_approval`，未经人工确认不得写回 LightRAG。

## 最小清单

```text
[ ] 解析 brief
[ ] 定位续写点
[ ] 加载或构造 Canon Capsule
[ ] 加载 manifest 或相邻章节文本
[ ] 加载 canon cards
[ ] 制定检索计划
[ ] 检索带 chunks/references 的 LightRAG 证据
[ ] 构造 Style Profile
[ ] 构造 Canon Context Pack
[ ] 写 Story Blueprint
[ ] 写 Scene Contract
[ ] 审校 Scene Contract
[ ] 写一个场景
[ ] 运行 Claim Audit
[ ] 运行 Continuity Audit
[ ] 运行 Style Audit
[ ] 定向修订问题
[ ] 重跑受影响审校
[ ] 保存分场景最终正文
[ ] 用 merge_scenes.py 合并为总体正文
[ ] 用户确认后才提取 delta package
```
