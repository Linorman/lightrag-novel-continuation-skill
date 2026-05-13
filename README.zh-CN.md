# LightRAG Novel Continuation Skill

这是一个用于“基于已有 LightRAG 知识库进行长篇系列小说续写”的中英双语 Skill 包。

本仓库包含：

- 英文版 Skill：[`SKILL.md`](./SKILL.md) 与 [`skills/en-US/`](./skills/en-US/)
- 中文版 Skill：[`SKILL.zh-CN.md`](./SKILL.zh-CN.md) 与 [`skills/zh-CN/`](./skills/zh-CN/)
- Brief 解析、检索规划、上下文包构造、大纲生成、审校、正文写作、修订、回写提取等 prompt 模板
- YAML schema 示例与 LightRAG adapter contract

## 核心思路

不要让 LightRAG 直接写小说。把 LightRAG 当作 **正史记忆层 / Canon Engine**：

1. 通过 `mixcontext`、`localcontext`、`globalcontext`、`naivecontext` 检索正史上下文。
2. 将检索结果压缩成 `Canon Context Pack`。
3. 先生成并审校大纲。
4. 分场景写正文。
5. 每个场景单独审校与修订。
6. 用户确认后，提取 delta cards 用于回写 LightRAG。

## 仓库结构

```text
.
├── SKILL.md                  # 英文默认 Skill
├── SKILL.zh-CN.md            # 中文 Skill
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

## 快速使用

把对应语言的 `SKILL.md` 作为模型指令文件。模型应先规划检索，再调用 LightRAG adapter，构造 Canon Context Pack 后再写正文。

## 推送到 GitHub

该目录已经在本地初始化为 git 仓库并完成一次提交。手动推送：

```bash
gh repo create Linorman/lightrag-novel-continuation-skill --private --source . --remote origin --push
```

或者先在 GitHub 创建空仓库后执行：

```bash
git remote add origin https://github.com/Linorman/lightrag-novel-continuation-skill.git
git branch -M main
git push -u origin main
```
