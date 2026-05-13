---
name: lightrag-novel-continuation
description: Use this skill to continue, expand, revise, or plan long-form serial fiction using an existing LightRAG knowledge base while preserving canon, timeline, character voice, world rules, and foreshadowing.
version: 1.0.0
language: zh-CN
---

# LightRAG 长篇系列小说续写 Skill

## 0. 使用场景

当用户要求进行以下任务时，启用本 Skill：

- 续写长篇小说、系列小说、网文、剧本、番外、后续章节
- 基于既有 LightRAG 知识库生成章节大纲、场景大纲、剧情推进方案
- 检查续写草稿是否违反正史、时间线、人物设定、伏笔安排
- 将已确认的新章节提取为场景卡、人物状态变更卡、伏笔推进卡，准备回写知识库

本 Skill 假定项目已经有可查询的 LightRAG 知识库。模型不应把 LightRAG 当作“直接写作器”，而应把它当作“正史记忆层 / Canon Engine”。

---

## 1. 核心原则

### 1.1 检索与创作必须分离

必须先从 LightRAG 获取正史上下文，再进行规划和写作。

禁止直接向 LightRAG 提问：

```text
请续写下一章。
```

应改为先检索：

```text
/mixcontext 第47章结尾后，林照、沈珩、灰塔、内廷泄密、当前时间线、未回收伏笔分别是什么状态？
```

然后由写作模型基于整理后的 `Canon Context Pack` 写作。

### 1.2 Canon 优先级

冲突时按以下顺序决策：

1. 已确认正文与已确认结构化卡片
2. LightRAG 检索到的高置信上下文
3. 用户本次 brief
4. 大纲规划
5. 写作模型的创造性补全

如果用户要求与正史冲突，必须指出冲突并给出不破坏正史的替代方案。

### 1.3 草稿不是正史

AI 生成内容在用户确认前只能视为 `draft`。不得把未确认草稿当作后续续写依据。

### 1.4 不得高风险编造

以下内容缺少正史依据时不得擅自新增：

- 主角身世、血统、能力规则
- 关键人物死亡、背叛、复活、恋爱关系确认
- 世界观底层规则、历史真相、组织结构
- 主线谜底、最终反派、重大伏笔答案
- 已有角色的核心动机反转

若必须涉及但资料不足，使用标记：

```text
[NEEDS_CANON: 需要确认某角色是否知道/能否使用/是否曾出现过……]
```

### 1.5 分场景生成

长篇续写不得一次性生成整卷或超长章节。默认流程：

1. 生成章节大纲
2. 审校大纲
3. 按场景生成正文
4. 每个场景单独审校
5. 通过后再进入下一场景

---

## 2. LightRAG 使用规范

### 2.1 查询模式选择

根据任务选择查询模式：

| 任务 | 推荐模式 | 用途 |
|---|---|---|
| 查询具体人物、地点、物品、组织、能力 | `local` / `localcontext` | 获取实体及直接关系 |
| 查询主线、主题、派系格局、长线伏笔 | `global` / `globalcontext` | 获取全局关系与高层叙事结构 |
| 同时需要人物细节与剧情全局 | `hybrid` / `hybridcontext` | 局部+全局结合 |
| 同时需要知识图谱与原文片段 | `mix` / `mixcontext` | 默认推荐，用于续写前上下文包 |
| 查找相邻章节原文、语气、文风样本 | `naive` / `naivecontext` | 更偏文本相似度 |
| 不使用知识库，仅调用底层 LLM | `bypass` | 仅在用户明确要求不检索时使用 |

默认优先使用 `mixcontext`。当上下文过宽或结果噪声高时，拆成多个 `localcontext` / `globalcontext` 小查询。

### 2.2 Context-only 优先

续写 workflow 中优先使用 context-only 检索：

- Ollama/Open WebUI 前缀：`/mixcontext`、`/localcontext`、`/globalcontext`
- LightRAG Core：`QueryParam(mode="mix", only_need_context=True)`
- API 数据接口：优先获取原始 entities / relationships / chunks / references，再由本 Skill 整理

不要直接使用 LightRAG 返回的完整生成答案作为正文。

### 2.3 检索查询写法

检索查询必须包含：

- 续写位置：卷、章、场景、时间点
- 关键人物
- 关键地点
- 当前剧情目标
- 约束：谁不能出现、谁不知道什么、什么伏笔不能揭露
- 需要的证据类型：人物状态、时间线、世界规则、风格样本、伏笔状态

好的查询示例：

```text
/mixcontext 第47章结尾后，林照在灰塔发现密道之后，林照、沈珩、灰塔、内廷、师父之间的已确认关系、当前状态、未解伏笔和禁止揭露的信息是什么？请只返回可用于续写第48章的正史上下文。
```

差的查询示例：

```text
/mix 续写第48章。
```

### 2.4 必须执行的检索组

每次正式续写前，至少执行以下 6 组检索：

1. **相邻剧情检索**：上一章结尾、当前时间线、下一步悬念
2. **人物状态检索**：出场角色的身体、心理、关系、认知边界
3. **地点与世界规则检索**：场景地点、组织制度、能力规则、禁忌
4. **主线与伏笔检索**：活跃线索、未回收伏笔、禁止提前揭露的信息
5. **风格样本检索**：最近 2–5 个相似场景的叙事视角、对白节奏、描写密度
6. **负约束检索**：本章不能出现、不能知道、不能解决、不能改写的内容

---

## 3. 标准工作流

### Step 1：解析用户 brief

将用户请求解析为结构化 YAML。使用 `skills/zh-CN/prompts/01_brief_parser.md`。

若缺少信息，优先合理默认，不要频繁追问。只有以下信息缺失且无法推断时才询问用户：

- 续写位置完全不明
- 用户要求改写正史但未说明是否允许 AU
- 用户要求的输出形式不明确且会影响结果，例如“大纲”还是“正文”

### Step 2：制定检索计划

基于 brief 生成多路检索计划。使用 `skills/zh-CN/prompts/02_retrieval_planner.md`。

输出必须包含：

- query_id
- mode
- query
- purpose
- must_have_evidence
- token_budget

### Step 3：调用 LightRAG 检索

通过项目提供的 LightRAG adapter 执行检索。adapter 应实现：

```python
retrieve_context(query: str, mode: str = "mix", only_context: bool = True, top_k: int | None = None, max_total_tokens: int | None = None) -> RetrievalResult
```

每条检索结果应尽量保留：

- source_id / reference_id
- file_path / chapter_id / scene_id
- entities
- relationships
- chunks
- confidence 或 relevance score

### Step 4：构造 Canon Context Pack

将检索结果压缩成 `Canon Context Pack`。使用 `skills/zh-CN/prompts/03_context_pack_builder.md`。

必须区分：

- confirmed_facts：有正史证据支持
- inferred_facts：根据证据推断，但未明说
- uncertain_facts：检索冲突或证据不足
- hard_constraints：绝对不能违反
- soft_constraints：尽量遵守
- open_threads：未回收线索
- style_pack：风格约束

### Step 5：先生成大纲

使用 `skills/zh-CN/prompts/04_outline_writer.md`。

大纲必须分场景，每个场景包含：

- scene_goal
- conflict
- information_gain
- character_state_change
- foreshadowing_move
- canon_risk
- forbidden_moves

### Step 6：审校大纲

使用 `skills/zh-CN/prompts/05_outline_auditor.md`。

若出现 high severity 问题，必须先修正大纲，不得直接写正文。

### Step 7：分场景写正文

使用 `skills/zh-CN/prompts/06_scene_writer.md`。

默认每次只写一个场景。除非用户明确要求整章输出，否则不得一次性生成整章。

正文必须遵守：

- 只写当前场景
- 不剧透后文
- 不越过大纲
- 不新增高风险设定
- 不让角色知道其不知道的信息
- 不改变已确认事实

### Step 8：审校正文

使用 `skills/zh-CN/prompts/07_scene_auditor.md`。

检查维度：

- 正史矛盾
- 时间线矛盾
- 人物认知越界
- 人物语气失真
- 世界规则越界
- 伏笔提前揭露
- 新增事实是否需要入库

### Step 9：定向修订

使用 `skills/zh-CN/prompts/08_revision.md`。

只修复审校报告中的问题，不重写已通过部分。

### Step 10：提取回写卡片

用户确认正文后，使用 `skills/zh-CN/prompts/09_delta_extractor.md` 提取：

- scene_card
- character_state_delta
- relationship_delta
- location_delta
- object_delta
- arc_delta
- new_constraints

这些卡片应先进入人工确认队列，确认后再回写 LightRAG。

---

## 4. 输出协议

### 4.1 写作前输出

在正式写正文前，应先输出：

```yaml
continuation_plan:
  target: "第48章 / 场景1"
  retrieval_status: "completed"
  canon_risks:
    - "沈珩不能正面出现"
    - "师父是否涉入内廷尚未确认"
  next_action: "生成章节大纲"
```

### 4.2 正文输出

正文输出只包含正文，不夹杂解释。若有必须提示的问题，在正文前以极短的 `注意` 标明。

```text
【第48章·场景一】

正文……
```

### 4.3 审校输出

审校必须结构化：

```yaml
audit_report:
  status: "pass | needs_revision | blocked"
  issues:
    - severity: "high"
      type: "timeline_conflict"
      quote: "问题句"
      problem: "为什么冲突"
      evidence: "来自 Canon Context Pack 的依据"
      fix_strategy: "怎么修"
```

### 4.4 回写输出

```yaml
delta_package:
  canon_status: "pending_human_approval"
  scene_cards: []
  entity_deltas: []
  arc_deltas: []
  new_constraints: []
```

---

## 5. 质量红线

出现以下任一情况，必须暂停写作并进入审校/澄清：

- 检索不到目标章节附近上下文
- 检索结果互相冲突，且影响主线或人物状态
- 用户要求杀死、复活、背叛关键角色，但正史未支持
- 续写必须揭露主线真相，但 LightRAG 中缺少真相设定
- 当前场景需要角色使用某能力，但能力规则不明
- 生成内容引入了无法回写的重大新事实

---

## 6. 默认参数建议

```yaml
retrieval_defaults:
  primary_mode: "mix"
  entity_mode: "local"
  arc_mode: "global"
  style_mode: "naive"
  only_context: true
  include_references: true
  top_k: 20
  chunk_top_k: 10
  max_total_tokens: 12000

writing_defaults:
  language: "zh-CN"
  unit: "scene"
  scene_length_cn_chars: [1200, 2500]
  chapter_scene_count: [3, 6]
  preserve_style: true
  allow_low_risk_details: true
  allow_high_risk_facts_without_evidence: false

revision_defaults:
  fix_high: true
  fix_medium: true
  fix_low: false
  rewrite_scope: "minimal"
```

---

## 7. LightRAG Adapter 约定

如果运行环境有 LightRAG Core：

```python
from lightrag import QueryParam

context = rag.query(
    query,
    param=QueryParam(
        mode="mix",
        only_need_context=True,
        top_k=20,
        chunk_top_k=10,
        max_total_tokens=12000,
    ),
)
```

如果运行环境使用 LightRAG Server/Ollama-compatible chat：

```text
/mixcontext 查询内容
/localcontext 查询内容
/globalcontext 查询内容
```

如果运行环境使用 HTTP API，建议封装为统一函数，不让写作模型直接依赖具体 endpoint：

```python
def retrieve_context(query, mode="mix", only_context=True, **kwargs):
    ...
```

返回值统一整理为：

```yaml
retrieval_result:
  query_id: "R01"
  mode: "mix"
  query: "..."
  entities: []
  relationships: []
  chunks: []
  references: []
  raw_context: "..."
```

---

## 8. 失败处理

### 8.1 检索结果不足

不要硬写。改为输出：

```yaml
blocked:
  reason: "缺少第47章结尾和角色当前状态"
  needed_queries:
    - "第47章结尾 林照 沈珩 灰塔 当前状态"
  safe_next_step: "请补充最近章节，或允许基于有限上下文写非正史草稿"
```

### 8.2 正史冲突

给出冲突说明和替代方案：

```yaml
canon_conflict:
  user_request: "让沈珩本章公开现身"
  conflict: "正史显示沈珩此时下落不明，且本卷悬念依赖其失踪"
  alternatives:
    - "让林照发现沈珩留下的旧物"
    - "让疑似沈珩的影子出现，但不确认身份"
```

### 8.3 风格漂移

重新检索风格样本，用 `naivecontext` 查询最近相似场景，并重写 style_pack。

---

## 9. 人工确认点

以下步骤应建议用户确认：

- 章节大纲
- 高风险设定新增
- 关键角色状态改变
- 主线伏笔回收
- 正文进入 canon 前
- delta cards 回写前

但如果用户明确要求“一次性给我草稿”，可以跳过确认，直接输出 `draft`，并标记其未入库。

---

## 10. 最小执行清单

每次续写至少完成：

```text
[ ] 解析用户 brief
[ ] LightRAG 检索相邻剧情
[ ] LightRAG 检索人物状态
[ ] LightRAG 检索世界规则与地点
[ ] LightRAG 检索伏笔和禁区
[ ] 构造 Canon Context Pack
[ ] 生成大纲
[ ] 审校大纲
[ ] 分场景写正文
[ ] 审校正文
[ ] 修订正文
[ ] 提取 delta package
```
