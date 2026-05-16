# LightRAG Novel Continuation Skill

这是一个中英双语 Codex Skill 包，用于基于已有 LightRAG 知识库续写长篇系列小说。

本 Skill 把 LightRAG 当作 **正史记忆层 / Canon Engine**，而不是直接写作器：

1. 把用户请求解析为结构化 brief。
2. 定位续写点，并加载相邻章节文本或 canon cards。
3. 加载短小的 Canon Capsule，固定带入稳定故事现状、世界观规则、主要人物、长期禁令和未解主线。
4. 构造按场景类型区分的 Style Profile，而不是只写泛泛文风要求。
5. 尽可能用 context-only 模式并带 chunk content 查询 LightRAG。
6. 把 capsule/manifest/cards/检索/文风证据压缩成带 source references 和硬 readiness 门禁的 Canon Context Pack。
7. 生成 Story Blueprint，明确场景价值转移、节拍、张力曲线、信息释放和节奏计划。
8. 生成并审校带证据依赖和收窄创作预算的 Scene Contract。
9. 在已批准 Scene Contract 内分场景写正文。
10. 分别运行 Claim、Continuity、Style 三类审校，再只修订目标问题。
11. 用户确认后，提取 delta cards，进入人工确认后的 LightRAG 入库队列。

## 仓库结构

```text
.
├── SKILL.md                  # 英文根级 Skill 入口
├── SKILL.zh-CN.md            # 中文根级说明入口，便于人工使用
└── skills/
    ├── en-US/
    │   ├── SKILL.md
    │   ├── prompts/
    │   ├── schemas/
    │   ├── config/
    │   └── examples/
    └── zh-CN/
        ├── SKILL.md
        ├── prompts/
        ├── schemas/
        ├── config/
        └── examples/
```

## 使用哪个入口

- 默认英文 Skill 使用仓库根目录 `SKILL.md`。
- 只安装英文语言包时，使用 `skills/en-US/SKILL.md`。
- 只安装中文语言包时，使用 `skills/zh-CN/SKILL.md`。
- `SKILL.zh-CN.md` 是中文镜像入口，便于人工阅读；多数 Codex Skill loader 只会自动加载名为 `SKILL.md` 的文件。

除非你的 Skill registry 支持重名 Skill，否则不要同时安装两个语言目录，因为它们使用同一个 skill name。

## 主要产物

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
- `chapter_final.md`
- `delta_package.yaml`

`skills/*/schemas/` 中的 schema 描述了结构化产物的预期形状。

## LightRAG 集成

本仓库在 `scripts/` 中提供确定性工具脚本。为了支持只安装单语言 Skill，`skills/en-US/scripts/` 和 `skills/zh-CN/scripts/` 中也各有一份相同脚本。

工作流中优先使用这些工具：

- `split_novel.py`：把清洗后的原文切分成 chapter manifest 和章节文件。
- `build_canon_cards.py`：从切分章节生成证据安全的 draft canon cards。
- `build_context_capsule.py`：从已确认 canon cards 生成短小可复用的 Canon Capsule。
- `build_style_profiles.py`：生成按场景类型区分的 Style Profile。
- `retrieve_context_pack.py`：合并 manifest、cards、style profile 和检索结果，生成 Canon Context Pack。
- `audit_draft_claims.py`：标记无证据高风险事实、创作预算越界和未批准命名实体引入。
- `audit_style.py`：标记禁用词、POV、类型文腔漂移、模型口癖和重复句式入口。
- `merge_scenes.py`：把通过审校的分场景最终正文合并为一个完整章节/文章正文。
- `lightrag_adapter.py`：归一化 LightRAG Core、HTTP 和复制的 chat-context 结果。

从已安装的 Skill 包中导入 adapter，并按环境选择后端：

```python
from scripts.lightrag_adapter import (
    normalize_chat_context,
    retrieve_context_core,
    retrieve_context_http,
)
```

`retrieve_context_core()` 用于进程内 LightRAG 对象，`retrieve_context_http()` 用于 LightRAG HTTP endpoint，`normalize_chat_context()` 用于用户复制 `/mixcontext` 等命令返回结果的场景。

标准返回结构和示例见 `skills/zh-CN/examples/lightrag_adapter_contract.md`。

## 验证

Windows 下运行 Codex skill validator 时建议强制 UTF-8：

```powershell
$env:PYTHONUTF8='1'
python C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py .
python C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\skills\en-US
python C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\skills\zh-CN
python -m pytest
```

这些 schema 是 YAML 形式的 JSON Schema，加载 YAML 后可交给 JSON Schema validator 使用。

## Notice

除非仓库所有者显式添加许可证，否则本仓库不授予许可证。本 Skill 包不包含私人小说正文或 LightRAG 数据库文件。
