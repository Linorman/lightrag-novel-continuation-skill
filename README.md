# LightRAG Novel Continuation Skill

Bilingual Codex skill package for continuing long-form serial fiction with an existing LightRAG knowledge base.

The skill treats LightRAG as a **Canon Engine**, not as a fiction writer:

1. Parse the user's request into a structured brief.
2. Plan canon retrieval across plot, characters, world rules, active threads, style, and negative constraints.
3. Query LightRAG in context-only mode when possible.
4. Compress retrieval results into a Canon Context Pack with source references.
5. Generate and audit an outline.
6. Write one scene at a time.
7. Audit and revise each scene.
8. After user approval, extract delta cards for a human-reviewed LightRAG ingestion queue.

## Repository Layout

```text
.
├── SKILL.md                  # English root skill entry
├── SKILL.zh-CN.md            # Chinese root skill entry for manual use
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

## Which Skill Entry To Use

- Use the repository root `SKILL.md` for the default English skill.
- Use `skills/en-US/SKILL.md` if installing only the English language package.
- Use `skills/zh-CN/SKILL.md` if installing only the Chinese language package.
- `SKILL.zh-CN.md` mirrors the Chinese entry for readers, but most Codex skill loaders only auto-load files named `SKILL.md`.

Avoid installing both language folders under the same skill registry at the same time unless your registry supports duplicate skill names.

## Main Artifacts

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

The schemas in `skills/*/schemas/` describe the expected shape of the structured artifacts.

## Integration

This repository now includes a reusable adapter at `scripts/lightrag_adapter.py`, with identical copies in `skills/en-US/scripts/` and `skills/zh-CN/scripts/` for language-only installs.

Import the adapter from the installed skill package and call the backend that matches your environment:

```python
from scripts.lightrag_adapter import (
    normalize_chat_context,
    retrieve_context_core,
    retrieve_context_http,
)
```

Use `retrieve_context_core()` for an in-process LightRAG object, `retrieve_context_http()` for a LightRAG HTTP endpoint, and `normalize_chat_context()` when the user has copied output from `/mixcontext` or similar commands.

See `skills/en-US/examples/lightrag_adapter_contract.md` for the normalized return shape and examples.

## Validation

On Windows, force UTF-8 when running the Codex skill validator:

```powershell
$env:PYTHONUTF8='1'
python C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py .
python C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\skills\en-US
python C:\Users\Administrator\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\skills\zh-CN
python -m pytest tests\test_lightrag_adapter.py
```

The schemas are YAML-form JSON Schema documents and can be used by any JSON Schema validator after loading YAML.

## Notice

No license is granted by this repository unless the owner adds one explicitly. The package contains no private novel text or LightRAG database files.
