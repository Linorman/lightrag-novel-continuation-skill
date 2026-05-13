# LightRAG Novel Continuation Skill

这是一个中英双语 Codex Skill 包，用于基于已有 LightRAG 知识库续写长篇系列小说。

本 Skill 把 LightRAG 当作 **正史记忆层 / Canon Engine**，而不是直接写作器：

1. 把用户请求解析为结构化 brief。
2. 围绕相邻剧情、人物状态、世界规则、活跃线索、文风和负约束制定检索计划。
3. 尽可能使用 context-only 模式查询 LightRAG。
4. 把检索结果压缩成带 source references 的 Canon Context Pack。
5. 生成并审校大纲。
6. 分场景写正文。
7. 每个场景单独审校和修订。
8. 用户确认后，提取 delta cards，进入人工确认后的 LightRAG 入库队列。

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
- `canon_context_pack.yaml`
- `chapter_outline.yaml`
- `outline_audit.yaml`
- `scene_S01_draft.md`
- `scene_S01_audit.yaml`
- `scene_S01_final.md`
- `delta_package.yaml`

`skills/*/schemas/` 中的 schema 描述了结构化产物的预期形状。

## LightRAG 集成

本仓库现在提供可复用 adapter：`scripts/lightrag_adapter.py`。为了支持只安装单语言 Skill，`skills/en-US/scripts/` 和 `skills/zh-CN/scripts/` 中也各有一份相同脚本。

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
python -m pytest tests\test_lightrag_adapter.py
```

这些 schema 是 YAML 形式的 JSON Schema，加载 YAML 后可交给 JSON Schema validator 使用。

## Notice

除非仓库所有者显式添加许可证，否则本仓库不授予许可证。本 Skill 包不包含私人小说正文或 LightRAG 数据库文件。
