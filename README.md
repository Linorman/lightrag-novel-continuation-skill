# LightRAG Novel Continuation Skill

Bilingual Codex skill package for continuing long-form serial fiction with an existing LightRAG knowledge base.

The skill treats LightRAG as a **Canon Engine**, not as a fiction writer:

1. Parse the user's request into a structured brief.
2. Locate the continuation point and load adjacent chapter text or canon cards.
3. Load a compact Canon Capsule for stable global story state, world rules, major characters, standing prohibitions, and open threads.
4. Build a scene-type-specific Style Profile instead of relying on generic style instructions.
5. Query LightRAG in context-only mode with chunk content when possible.
6. Compress capsule/manifest/cards/retrieval/style evidence into a Canon Context Pack with source references and hard readiness gates.
7. Build a Story Blueprint for scene value shift, beat sequence, tension curve, information release, and pacing.
8. Generate and audit a Scene Contract with evidence dependencies and a narrow creative budget.
9. Write one scene at a time within the approved Scene Contract.
10. Run separate Claim, Continuity, and Style audits, then revise only targeted issues.
11. After user approval, extract delta cards for a human-reviewed LightRAG ingestion queue.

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

The schemas in `skills/*/schemas/` describe the expected shape of the structured artifacts.

## Integration

This repository includes deterministic tool scripts in `scripts/`, with identical copies in `skills/en-US/scripts/` and `skills/zh-CN/scripts/` for language-only installs.

Use these tools to prepare and gate the workflow:

- `split_novel.py`: split cleaned source text into a chapter manifest and chapter files.
- `build_canon_cards.py`: create evidence-safe draft canon cards from split chapters.
- `build_context_capsule.py`: build a compact reusable Canon Capsule from confirmed canon cards.
- `build_style_profiles.py`: build scene-type Style Profile artifacts.
- `retrieve_context_pack.py`: merge manifest, cards, style profile, and retrieval results into a Canon Context Pack.
- `audit_draft_claims.py`: flag unsupported high-risk claims, creative-budget violations, and unapproved named-entity introductions.
- `audit_style.py`: flag taboo phrase, POV, genre-voice drift, model-favored tics, and repeated sentence openings.
- `merge_scenes.py`: merge approved per-scene final prose files into one chapter/article manuscript.
- `lightrag_adapter.py`: normalize LightRAG Core, HTTP, and copied chat-context results.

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
python -m pytest
```

The schemas are YAML-form JSON Schema documents and can be used by any JSON Schema validator after loading YAML.

## Notice

No license is granted by this repository unless the owner adds one explicitly. The package contains no private novel text or LightRAG database files.
