# LightRAG Novel Continuation Skill

Bilingual skill package for continuing long-form serial fiction with an existing LightRAG knowledge base.

This repository contains:

- English skill: [`SKILL.md`](./SKILL.md) and [`skills/en-US/`](./skills/en-US/)
- Chinese skill: [`SKILL.zh-CN.md`](./SKILL.zh-CN.md) and [`skills/zh-CN/`](./skills/zh-CN/)
- Prompt templates for brief parsing, retrieval planning, context-pack building, outlining, auditing, writing, revision, and LightRAG writeback
- YAML schema examples and LightRAG adapter contracts

## Core idea

Do not ask LightRAG to write the novel directly. Use LightRAG as the **Canon Engine**:

1. Retrieve canon context with `mixcontext`, `localcontext`, `globalcontext`, and `naivecontext`.
2. Compress retrieval results into a `Canon Context Pack`.
3. Generate and audit an outline.
4. Write one scene at a time.
5. Audit and revise each scene.
6. After human approval, extract delta cards for LightRAG ingestion.

## Suggested repository layout

```text
.
├── SKILL.md                  # English default skill
├── SKILL.zh-CN.md            # Chinese skill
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

## Quick start

Use the relevant `SKILL.md` as the model instruction file. The model should first run retrieval planning, then call the LightRAG adapter, then build a Canon Context Pack before writing prose.

## GitHub push

This repository is already initialized locally with one commit. To push it manually:

```bash
gh repo create Linorman/lightrag-novel-continuation-skill --private --source . --remote origin --push
```

Or, after creating an empty remote repository:

```bash
git remote add origin https://github.com/Linorman/lightrag-novel-continuation-skill.git
git branch -M main
git push -u origin main
```
