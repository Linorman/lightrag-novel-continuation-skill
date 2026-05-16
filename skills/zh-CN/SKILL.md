---
name: lightrag-novel-continuation
description: 基于已有 LightRAG 知识库续写、扩写、修订、审校和维护长篇系列小说。适用于正史安全续写、章节或场景规划、Scene Contract、事实主张审校、连续性审校、Style Profile 文风保持、伏笔控制，以及从已确认正文中提取可回写 LightRAG 的 delta cards。
---

# LightRAG 长篇小说续写

使用本 Skill 基于已有 LightRAG 知识库续写长篇小说，同时保护正史、时间线、人物状态、世界规则、叙事声音和伏笔安排。

这是正史安全 workflow，不是直接写作 prompt。把 LightRAG 当作证据层之一，把 chapter manifest、canon cards、Style Profile 和 Scene Contract 当作正文写作的硬边界。

## 资源地图

只加载当前步骤需要的资源。

- `config/defaults.yaml`：检索、写作、审校和修订默认参数。
- `scripts/lightrag_adapter.py`：可复用 Python adapter，支持 LightRAG Core、HTTP API、复制粘贴的 chat/context 结果归一化。
- `prompts/00_context_capsule_builder.md`：把稳定、全局、高频使用的正史信息压缩为每次创作固定带入的 Canon Capsule。
- `prompts/01_brief_parser.md`：把用户请求解析为结构化 brief。
- `prompts/02_retrieval_planner.md`：生成多路 LightRAG 检索计划。
- `prompts/03_context_pack_builder.md`：把 manifest、canon cards、Style Profile、检索结果和用户 brief 合成为 Canon Context Pack。
- `prompts/04_style_profile_builder.md`：基于相邻或同类样本构造按场景类型区分的 Style Profile。
- `prompts/05_story_blueprint_writer.md`：在 Scene Contract 前设计受证据约束的场景节拍、价值转移、信息释放和节奏计划。
- `prompts/05_scene_contract_writer.md`：生成有边界的 Scene Contract。
- `prompts/06_contract_auditor.md`：在写正文前审校 Scene Contract。
- `prompts/07_scene_writer.md`：在契约内写一个已批准场景。
- `prompts/08_claim_auditor.md`：只审校事实主张。
- `prompts/09_continuity_auditor.md`：审校时间线、状态、认知、因果链和活跃线索连续性。
- `prompts/10_style_auditor.md`：只对照 Style Profile 审校文风。
- `prompts/11_revision.md`：只修订审校指出的问题，不新增事实。
- `prompts/12_delta_extractor.md`：从用户已确认正文中提取供人工确认回写的 delta cards。
- `schemas/manifest.schema.yaml`、`schemas/context_capsule.schema.yaml`、`schemas/canon_card.schema.yaml`、`schemas/style_profile.schema.yaml`、`schemas/context_pack.schema.yaml`、`schemas/story_blueprint.schema.yaml`、`schemas/scene_contract.schema.yaml`、`schemas/claim_audit.schema.yaml`、`schemas/continuity_audit.schema.yaml`、`schemas/style_audit.schema.yaml`、`schemas/delta_package.schema.yaml`：进入下一步前检查产物结构。
- `examples/lightrag_adapter_contract.md`：项目没有 adapter 约定时读取。
- `examples/runbook.md`：需要端到端示例时读取。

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

选择能满足用户请求的最小工作流。

| 用户请求 | 必要流程 |
|---|---|
| 续写章节或写下一场景 | Brief -> 定位续写点 -> 加载 Canon Capsule + manifest/cards -> Style Profile -> 检索计划 -> 检索 -> Canon Context Pack -> Story Blueprint -> Scene Contract -> 契约审校 -> 场景草稿 -> Claim Audit -> Continuity Audit -> Style Audit -> 定向修订 |
| 只要场景方案 | Brief -> 定位续写点 -> 加载 Canon Capsule + manifest/cards -> Style Profile -> 检索 -> Canon Context Pack -> Story Blueprint -> Scene Contract -> 契约审校 |
| 审校已有草稿 | Brief -> 围绕草稿查证据 -> Canon Context Pack -> Claim Audit -> Continuity Audit -> Style Audit |
| 修订已有草稿 | 先审校，除非用户已提供有效的事实、连续性和文风审校 -> 定向修订 -> 重跑受影响审校 |
| 提取 LightRAG 回写卡片 | 只使用用户已确认正文 -> delta extractor -> 人工确认队列 |
| 用户要求快速一次性草稿 | 仍应内部定位上下文并构造精简 Context Pack；输出标记为 draft，不视为正史安全续写 |

只有在缺失信息会实质改变任务且无法推断时才追问：

- 续写位置未知；
- 用户要求改写正史但未说明是否允许 AU 或非正史版本；
- 输出形式在 Scene Contract、正文、审校、修订或 delta 提取之间不明确；
- 没有 LightRAG adapter、endpoint、复制的上下文、manifest 或 canon cards。

## 硬门禁

所有门禁通过前，不要写正史安全正文：

1. 已在 manifest 或用户提供的原文上下文中定位续写点。
2. 已加载 Canon Capsule；若不存在，先从 confirmed canon cards 构造，或明确标记为 missing/partial。
3. 已加载相邻章节文本或 canon cards。
4. 主要人物状态和认知边界明确。
5. 存在匹配目标场景类型的 Style Profile。
6. Canon Context Pack 的 `readiness.status` 为 `ready`。
7. Story Blueprint 明确场景价值转移、压力源、信息释放计划和 forbidden story moves。
8. Scene Contract 没有无证据高风险依赖，并承接 Story Blueprint。
9. Contract Audit 批准进入写作。
10. 正文草稿通过 Claim Audit、Continuity Audit 和 Style Audit，或已定向修订并重审。

门禁失败时，先补检索、构造缺失 cards/profile、询问续写点；只有用户明确允许时，才输出标明非正史的探索草稿。

## 正史规则

### 证据优先级

事实冲突时按以下顺序决策：

1. 已确认正文、chapter manifest、已批准 canon cards。
2. 带 source references 和 chunk content 的高置信 LightRAG 证据。
3. 用户本次 brief。
4. 本轮已批准 Scene Contract。
5. Scene Contract 创作预算内的低风险补写。

未获用户确认的生成文本永远不是正史。

### 证据台账与创作预算

写作前，Canon Context Pack 必须区分：

- `A_confirmed`：可作为正史使用的直接证据事实。
- `B_inferred`：谨慎推断，可辅助规划，但不得伪装成新增正史。
- `C_style`：来自原文样本的文风观察。
- `D_forbidden`：不得出现的事实、揭露、动作和语气。
- `E_gaps`：缺失事实，必须继续检索、模糊处理或标记 `[NEEDS_CANON: ...]`。

每个 Scene Contract 必须声明：

- `low_risk_allowed`：感官细节、走位、天气、临时道具、普通路人。
- `requires_evidence`：新动机、新关系、新能力、新组织、新地点、新设定、时间线推进。
- `forbidden_without_approval`：死亡、背叛、恋爱确认、永久伤残、重大揭露、能力突破、世界规则变化等高风险事实。

低风险细节必须可逆：删掉后不改变正史。

## 检索规则

不要让 LightRAG 直接写小说。先检索上下文、归一化结果，再压缩为 Canon Context Pack，之后才能写。

优先使用 context-only 检索：

- Open WebUI 风格：`/mixcontext`、`/localcontext`、`/globalcontext`、`/hybridcontext`、`/naivecontext`。
- LightRAG Core：`QueryParam(mode="mix", only_need_context=True)`。
- HTTP adapter：发送 `only_need_context: true`、`include_chunk_content: true`，并保留标准化 entities、relationships、chunks、references、scores 和 raw context。

必要证据覆盖：

1. `adjacent_plot`：上一章结尾、当前时间线、直接钩子。
2. `character_states`：身体状态、心理状态、目标、关系、资源、认知边界。
3. `location_world_rules`：当前地点、组织规则、能力规则、禁忌、移动约束。
4. `active_threads`：主线、支线、未解线索、伏笔状态。
5. `style_samples`：目标场景类型的相邻或同类 2-5 个样本。
6. `negative_constraints`：不能出现、不能知道、不能解决、不能改写的内容。

如果 LightRAG 没有返回 chunks，且 canon cards 不能替代缺失证据，必须阻塞写作或继续定向检索。

## 标准流程

### 1. 解析 Brief

使用 `prompts/01_brief_parser.md`，并按 `schemas/brief.schema.yaml` 检查。

### 2. 定位续写点

使用 chapter manifest 或用户提供的原文上下文确定当前章/场景边界、上一章、下一章、当前时间点和直接钩子。没有 manifest 时，先询问位置或构造临时 manifest。

### 3. 加载 Canon Capsule 和正史状态

加载 `canon_capsule.yaml`、相邻章节文本和 canon cards。缺少 capsule 但已有 confirmed canon cards 时，先运行 `scripts/build_context_capsule.py` 或使用 `prompts/00_context_capsule_builder.md`，并按 `schemas/context_capsule.schema.yaml` 检查。缺少 cards 时先运行 `scripts/build_canon_cards.py`，再按 `schemas/canon_card.schema.yaml` 检查。人物 `knows` 和 `does_not_know` 是硬约束。

### 4. 计划并执行检索

使用 `prompts/02_retrieval_planner.md`。只检索证据和上下文，不生成正文。用 `scripts/lightrag_adapter.py` 归一化结果。

### 5. 构造 Style Profile

使用 `scripts/build_style_profiles.py` 或 `prompts/04_style_profile_builder.md`。按 `schemas/style_profile.schema.yaml` 检查。按场景类型建立 profile；有相邻或同类样本时，不用全书平均风格代替。

### 6. 构造 Canon Context Pack

使用 `scripts/retrieve_context_pack.py` 或 `prompts/03_context_pack_builder.md`，并把 Canon Capsule 放入 Context Pack。按 `schemas/context_pack.schema.yaml` 检查。相邻剧情、主要人物状态、认知边界、高风险证据、source refs 或 Style Profile 缺失时阻塞。

### 7. 写 Story Blueprint

使用 `prompts/05_story_blueprint_writer.md`，并按 `schemas/story_blueprint.schema.yaml` 检查。蓝图必须明确 scene value shift、beat sequence、信息释放、保留的秘密和节奏计划。蓝图 blocked 时不得进入契约。

### 8. 写并审校 Scene Contract

使用 `prompts/05_scene_contract_writer.md`，把 Story Blueprint 转成有证据依赖和创作预算的契约，然后使用 `prompts/06_contract_auditor.md`。按 `schemas/scene_contract.schema.yaml` 检查。contract audit 不是 `pass` 时不得写正文。

### 9. 写一个场景

使用 `prompts/07_scene_writer.md`。只写指定 `scene_id`，且必须在已批准 Scene Contract 和 Style Profile 内。

### 10. 分离三类审校

必须运行：

- `scripts/audit_draft_claims.py` 加 `prompts/08_claim_auditor.md`：检查事实证据和创作预算越界。
- `prompts/09_continuity_auditor.md`：检查状态、时间线、因果、认知和线索推进。
- `scripts/audit_style.py` 加 `prompts/10_style_auditor.md`：只检查 Style Profile 贴合度。

### 11. 定向修订

使用 `prompts/11_revision.md`。先修事实和连续性，再修文风。修订改变事实时重跑 Claim Audit；改变状态推进时重跑 Continuity Audit；改变叙事声音时重跑 Style Audit。

### 12. 合并最终场景

每个已批准场景都保存为独立的 `scene_<id>_final.md`。多场景输出在受影响审校通过后，运行 `scripts/merge_scenes.py` 生成总体章节/文章正文，例如 `chapter_048_final.md`。交付时同时给出分场景正文和合并后的总体正文。

### 13. 用户确认后提取 Delta Cards

只有用户确认正文后，才使用 `prompts/12_delta_extractor.md`。按 `schemas/delta_package.schema.yaml` 检查。Delta cards 在人工确认前必须保持 `canon_status: pending_human_approval`。

## 输出协议

规划和审校步骤默认输出结构化 YAML，除非用户要求其他格式。正文只输出正文。多场景任务必须同时交付分场景最终正文和由 `scripts/merge_scenes.py` 生成的总体正文。只有遇到阻塞性正史问题时，才允许极短说明。

阻塞时输出：

```yaml
blocked:
  reason: "缺少相邻章节、主要人物认知边界或 Style Profile。"
  impact: "无法安全写出正史安全 Scene Contract。"
  needed_evidence: []
  safe_next_step: "提供最近章节、运行定向检索、构造缺失 cards/profile，或允许非正史探索草稿。"
```

正史冲突时输出：

```yaml
canon_conflict:
  user_request: "..."
  conflict: "..."
  source_refs: []
  alternatives: []
```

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
