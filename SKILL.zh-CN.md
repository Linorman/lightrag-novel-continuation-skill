---
name: lightrag-novel-continuation
description: 基于已有 LightRAG 知识库续写、扩写、修订、审校和维护长篇系列小说。适用于网文或长篇小说续写、章节和场景规划、正史安全写作、连续性审校、文风保持、伏笔控制，以及从已确认正文中提取可回写 LightRAG 的增量卡片。
---

# LightRAG 长篇小说续写

这是仓库根目录的中文 Skill 入口，用于基于已有 LightRAG 知识库续写长篇小说，同时保护正史、时间线、人物状态、世界规则、叙事声音和伏笔安排。

把 LightRAG 当作正史记忆层，而不是直接写作器。先检索证据，再压缩成 Canon Context Pack，然后规划、写作、审校、修订并提取增量卡片。

## 资源地图

只加载当前步骤需要的资源。

- `skills/zh-CN/config/defaults.yaml`：检索、写作、修订默认参数。
- `scripts/lightrag_adapter.py`：可复用 Python adapter，支持 LightRAG Core、HTTP API、复制粘贴的 chat/context 结果归一化。
- `skills/zh-CN/prompts/01_brief_parser.md`：把用户请求解析为结构化 brief。
- `skills/zh-CN/prompts/02_retrieval_planner.md`：生成多路 LightRAG 检索计划。
- `skills/zh-CN/prompts/03_context_pack_builder.md`：把检索结果压缩成 Canon Context Pack。
- `skills/zh-CN/prompts/04_outline_writer.md`：生成正史安全的章节或场景大纲。
- `skills/zh-CN/prompts/05_outline_auditor.md`：在写正文前审校大纲。
- `skills/zh-CN/prompts/06_scene_writer.md`：写一个已批准场景。
- `skills/zh-CN/prompts/07_scene_auditor.md`：审校单个场景草稿。
- `skills/zh-CN/prompts/08_revision.md`：只修复审校指出的问题。
- `skills/zh-CN/prompts/09_delta_extractor.md`：提取已确认正文的回写卡片。
- `skills/zh-CN/schemas/*.schema.yaml`：在进入下一步前检查产物结构。
- `skills/zh-CN/examples/lightrag_adapter_contract.md`：项目没有 adapter 约定时读取。
- `skills/zh-CN/examples/runbook.md`：需要端到端示例时读取。

## 工作模式

选择能满足用户请求的最小工作流。

| 用户请求 | 必要流程 |
|---|---|
| 续写章节或写下一场景 | Brief -> 检索计划 -> 检索 -> Canon Context Pack -> 大纲 -> 大纲审校 -> 场景草稿 -> 场景审校 -> 修订 |
| 只要大纲或剧情方案 | Brief -> 检索计划 -> 检索 -> Canon Context Pack -> 大纲 -> 大纲审校 |
| 审校已有草稿 | Brief -> 围绕草稿主张制定检索计划 -> 检索 -> Canon Context Pack -> 场景或大纲审校 |
| 修订已有草稿 | 先审校，除非用户已提供有效审校报告 -> 定向修订 |
| 提取 LightRAG 回写卡片 | 只使用用户已确认正文 -> delta extractor -> 人工确认队列 |
| 用户要求快速一次性草稿 | 仍应内部检索并构造精简上下文包；输出标记为 draft，不视为正史 |

只有在缺失信息会实质改变任务且无法推断时才追问：

- 续写位置未知；
- 用户要求改写正史但未说明是否允许 AU 或非正史版本；
- 输出形式在大纲、正文、审校、回写提取之间不明确；
- 没有 LightRAG adapter、endpoint 或已检索上下文。

## 正史规则

### 证据优先级

事实冲突时按以下顺序决策：

1. 已确认正文和已批准结构化正史卡片。
2. 带 source reference 的高置信 LightRAG 检索证据。
3. 用户本次 brief。
4. 本轮已批准大纲。
5. 低风险创作补全。

未获用户确认的生成文本永远不是正史。

### 证据分层

Canon Context Pack 中的重要信息必须分类。

- `confirmed_facts`：由原文或已批准卡片直接支持。
- `inferred_facts`：证据可推断但未直接明说；必须写出依据和置信度。
- `uncertain_facts`：证据冲突、过期、缺失或较弱。
- `hard_constraints`：绝对不能违反的约束。
- `soft_constraints`：应尽量保持的偏好或模式。

必要高风险信息缺少证据时，使用 `[NEEDS_CANON: ...]` 标记，或阻塞，不要硬编。

### 高风险事实

没有正史依据或明确非正史许可时，不得新增：

- 主角身世、血统、命运、能力体系规则；
- 关键人物死亡、背叛、复活、恋爱确认、怀孕、永久伤残；
- 世界观底层规则、历史真相、组织层级、政治结构、宇宙观；
- 主线谜底、最终反派、预言含义、重大伏笔回收；
- 既有角色核心动机反转、秘密阵营、道德立场翻转。

低风险细节可以补写，但不得改变正史：感官纹理、临场动作、天气、临时路人、非关键物件、轻微走位。

## 检索规则

### 检索与创作分离

不要让 LightRAG 直接写小说。

错误：

```text
/mix 续写第48章。
```

正确：

```text
/mixcontext 第47章后，林照、沈珩、灰塔、内廷泄密相关的已确认状态、未解线索、禁止揭露内容和文风约束是什么？
```

只有当检索结果被压缩为 Canon Context Pack 后，才进入规划和写作。

### 查询模式选择

| 任务 | 推荐模式 | 用途 |
|---|---|---|
| 具体人物、物品、地点、组织、能力 | `local` / `localcontext` | 实体事实与直接关系 |
| 主线、主题、派系格局、伏笔网络 | `global` / `globalcontext` | 高层叙事结构 |
| 人物细节加整体剧情背景 | `hybrid` / `hybridcontext` | 局部和全局证据结合 |
| 知识图谱加原文片段 | `mix` / `mixcontext` | 续写前默认模式 |
| 相邻原文、语气、节奏、近期场景文风 | `naive` / `naivecontext` | 文本相似度检索 |
| 无知识库 | `bypass` | 仅在用户明确禁用检索时使用 |

优先使用 context-only 检索：

- Open WebUI 风格：`/mixcontext`、`/localcontext`、`/globalcontext`、`/hybridcontext`、`/naivecontext`。
- LightRAG Core：`QueryParam(mode="mix", only_need_context=True)`。
- HTTP adapter：返回标准化 entities、relationships、chunks、references、scores 和 raw context。

### 必要检索覆盖

正式续写前，至少覆盖以下证据组：

1. `adjacent_plot`：上一章结尾、当前时间线、直接钩子。
2. `character_states`：身体状态、心理状态、目标、关系、资源、认知边界。
3. `location_world_rules`：当前地点、组织规则、能力规则、禁忌、移动约束。
4. `active_threads`：主线、支线、未解线索、伏笔状态。
5. `style_samples`：最近或相似的 2-5 个场景，用于 POV、叙事距离、对白节奏、描写密度。
6. `negative_constraints`：不能出现、不能知道、不能解决、不能改写的内容。

检索噪声高时，按实体、地点、线索、文风拆小查询。检索不足时，记录 `context_gaps` 并先补充定向查询。

## 标准流程

### 1. 解析 Brief

使用 `skills/zh-CN/prompts/01_brief_parser.md`。产出 `brief`，并按 `skills/zh-CN/schemas/brief.schema.yaml` 检查结构。

优先合理默认。即使用户要求直接正文，也应内部先生成大纲，除非用户明确禁止规划。

### 2. 制定检索计划

使用 `skills/zh-CN/prompts/02_retrieval_planner.md`。产出 `retrieval_plan`，包含具体查询、模式、必要证据、token 预算和停止条件。按 `skills/zh-CN/schemas/retrieval_plan.schema.yaml` 检查结构。

每条查询应包含续写位置、关键人物、地点、剧情目标、禁止揭露、认知边界和证据类型。

### 3. 调用 LightRAG

使用项目 adapter。若没有 adapter，读取 `skills/zh-CN/examples/lightrag_adapter_contract.md`，询问可用接口，或使用用户提供的已检索文本。

把每条结果标准化：

```yaml
retrieval_result:
  query_id: "R01_adjacent_plot"
  mode: "mix"
  query: "..."
  raw_context: "..."
  entities: []
  relationships: []
  chunks: []
  references: []
  metadata:
    scores: []
    warnings: []
```

保留 source references。除非用户要求证据，不要粘贴长段原文。

### 4. 构造 Canon Context Pack

使用 `skills/zh-CN/prompts/03_context_pack_builder.md`。按 `skills/zh-CN/schemas/context_pack.schema.yaml` 检查结构。

上下文包是后续写作契约，应短而密。必须包含：

- 检索覆盖与缺口；
- 时间线和当前场景边界；
- confirmed、inferred、uncertain facts；
- 人物状态和认知边界；
- hard 和 soft constraints；
- 活跃线索及本章允许推进方式；
- style pack 和禁用文风动作；
- 供后续审校使用的 source index。

仍有高影响缺口时阻塞。

### 5. 写大纲并审校

先用 `skills/zh-CN/prompts/04_outline_writer.md`，再用 `skills/zh-CN/prompts/05_outline_auditor.md`。按 `skills/zh-CN/schemas/outline.schema.yaml` 和 `skills/zh-CN/schemas/audit.schema.yaml` 检查结构。

大纲必须按场景组织，每个场景包含：

- 场景目标；
- 外部和内部冲突；
- 一个主要信息增量；
- 人物和关系状态变化；
- 伏笔动作；
- 正史风险；
- 禁止动作；
- 退出钩子。

大纲审校存在 high severity 问题时，必须先修大纲，不得直接写正文。

### 6. 写一个场景

使用 `skills/zh-CN/prompts/06_scene_writer.md`。只写指定 `scene_id`。

场景必须：

- 遵守 hard constraints；
- 保持人物认知边界；
- 避免无证据高风险事实；
- 跟随已批准大纲；
- 不提前剧透后续场景；
- 匹配 `style_pack`；
- 以大纲批准的 exit hook 结束。

需要但缺失的事实用 `[NEEDS_CANON: ...]`，不要补造。

### 7. 审校并修订场景

使用 `skills/zh-CN/prompts/07_scene_auditor.md`。若状态为 `needs_revision`，使用 `skills/zh-CN/prompts/08_revision.md`。

修订必须定向：

- 默认只修 high 和 medium 问题；
- 保留已通过正文；
- 不改变已批准情节结构；
- 修复认知越界时，优先改为怀疑、局部观察或模糊化，而不是直接知道真相。

若修订影响正史、时间线或人物认知，修订后再次审校。

### 8. 用户确认后提取 Delta Cards

只有用户确认正文后，才使用 `skills/zh-CN/prompts/09_delta_extractor.md`。按 `skills/zh-CN/schemas/delta_package.schema.yaml` 检查结构。

Delta cards 不会自动成为正史，必须标记：

```yaml
canon_status: "pending_human_approval"
```

只提取已确认正文中明确发生的变化。不要把梦境、谎言、修辞、传闻、误会当成确认事实，除非正文明确确认。

## 输出协议

规划和审校步骤默认输出结构化 YAML，除非用户要求其他格式。

写正文前输出精简计划：

```yaml
continuation_plan:
  target: "第48章 / 场景1"
  retrieval_status: "completed"
  canon_risks:
    - "沈珩不能正面出现。"
    - "师父是否涉入内廷尚未确认。"
  next_action: "生成章节大纲。"
```

正文只输出正文。只有遇到阻塞性正史问题时，才允许在正文前加极短说明。

阻塞时输出：

```yaml
blocked:
  reason: "缺少第47章结尾和当前人物状态。"
  impact: "无法安全判断场景入场状态。"
  needed_evidence:
    - "第47章结尾"
    - "林照和沈珩当前状态"
  safe_next_step: "提供最近章节、执行列出的检索查询，或允许非正史探索草稿。"
```

正史冲突时输出：

```yaml
canon_conflict:
  user_request: "让沈珩本章公开现身。"
  conflict: "检索到的正史显示沈珩下落不明，本卷悬念依赖其缺席。"
  source_refs: []
  alternatives:
    - "让林照发现沈珩留下的旧物。"
    - "出现疑似沈珩的身影，但不确认身份。"
```

## 质量闸门

出现以下情况时，暂停写作，转入检索、审校或澄清：

- 检索不到目标章节附近上下文；
- 检索在主线、时间线或人物状态上冲突；
- 角色会知道其尚未得知的信息；
- 用户要求关键人物死亡、复活、背叛或永久改变，但缺少证据；
- 必须回收主线谜底，但正史未提供真相；
- 能力、组织、移动或世界规则机制不清；
- 生成正文引入无法安全回写的高风险事实。

## 最小清单

标准续写至少完成：

```text
[ ] 解析 brief
[ ] 制定检索计划
[ ] 检索相邻剧情
[ ] 检索人物状态
[ ] 检索地点和世界规则
[ ] 检索主线、伏笔和禁止揭露
[ ] 检索文风样本
[ ] 构造 Canon Context Pack
[ ] 生成大纲
[ ] 审校大纲
[ ] 写一个场景
[ ] 审校场景
[ ] 必要时修订场景
[ ] 用户确认后提取 delta package
```
