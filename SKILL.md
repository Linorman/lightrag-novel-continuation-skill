---
name: lightrag-novel-continuation
description: Use this skill to continue, expand, revise, audit, and maintain long-form serial fiction with an existing LightRAG knowledge base while preserving canon, timeline, character voice, world rules, and foreshadowing.
version: 1.1.0
language: en-US
---

# LightRAG Long-Form Serial Fiction Continuation Skill

## 0. When to use this skill

Activate this skill when the user asks to:

- continue a long-form novel, serial fiction project, web novel, screenplay, side story, or later chapter;
- generate a chapter outline, scene outline, plot plan, or continuation strategy from an existing LightRAG knowledge base;
- audit a continuation draft for canon, timeline, character, worldbuilding, or foreshadowing conflicts;
- extract confirmed new scene cards, character-state deltas, relationship deltas, arc deltas, and constraints for later LightRAG ingestion.

This skill assumes the project already has a queryable LightRAG knowledge base. Treat LightRAG as a **Canon Engine**, not as a direct fiction writer.

---

## 1. Core principles

### 1.1 Retrieval and creation must be separate

Always retrieve canon context from LightRAG before planning or writing.

Do **not** ask LightRAG directly:

```text
Continue the next chapter.
```

Instead, retrieve context first:

```text
/mixcontext After the ending of Chapter 47, what are the confirmed states of Lin Zhao, Shen Heng, the Gray Tower, the Inner Court leak, the current timeline, and unresolved foreshadowing?
```

Then write from a structured `Canon Context Pack` built from the retrieval results.

### 1.2 Canon priority order

When information conflicts, decide in this order:

1. Confirmed main text and confirmed structured canon cards
2. High-confidence LightRAG retrieval context
3. The user's current brief
4. The generated outline
5. Creative interpolation by the writing model

If the user requests something that conflicts with canon, state the conflict and propose a canon-safe alternative.

### 1.3 Drafts are not canon

AI-generated text is `draft` until the user explicitly approves it. Never use unapproved draft text as later canon.

### 1.4 Do not invent high-risk canon

Do not create the following without canon support:

- protagonist origin, bloodline, or power-system rules;
- death, betrayal, resurrection, or confirmed romance of major characters;
- foundational world rules, historical truth, organization hierarchy, or political structure;
- main mystery answers, final antagonist identity, or major foreshadowing payoff;
- core-motivation reversal for an established character.

When a required detail is missing, mark it explicitly:

```text
[NEEDS_CANON: confirm whether this character knows / can use / has encountered ...]
```

### 1.5 Generate scene by scene

Do not generate an entire volume or a very long chapter in one pass. Default workflow:

1. Build the chapter outline
2. Audit the outline
3. Write one scene at a time
4. Audit each scene
5. Revise only after audit
6. Extract deltas after user approval

---

## 2. LightRAG usage rules

### 2.1 Query mode selection

Choose retrieval mode by task:

| Task | Recommended mode | Purpose |
|---|---|---|
| Specific character, place, object, faction, ability | `local` / `localcontext` | Entity-level facts and direct relationships |
| Main arc, themes, faction map, long-term foreshadowing | `global` / `globalcontext` | Higher-level narrative structure |
| Character details plus broader plot context | `hybrid` / `hybridcontext` | Combine local and global evidence |
| Knowledge graph plus text chunks | `mix` / `mixcontext` | Default before continuation work |
| Adjacent chapter text, style, or prose samples | `naive` / `naivecontext` | Text-similarity-focused retrieval |
| No knowledge base, only underlying LLM | `bypass` | Use only when the user explicitly disables retrieval |

Default to `mixcontext`. If the retrieved context is too broad or noisy, split the request into smaller `localcontext` and `globalcontext` queries.

### 2.2 Prefer context-only retrieval

For this workflow, prefer context-only retrieval:

- Ollama / Open WebUI-style prefixes: `/mixcontext`, `/localcontext`, `/globalcontext`
- LightRAG Core: `QueryParam(mode="mix", only_need_context=True)`
- API-style adapter: retrieve raw `entities`, `relationships`, `chunks`, and `references` before writing

Do not use LightRAG's generated answer directly as final prose.

### 2.3 Retrieval query requirements

A retrieval query should include:

- continuation position: volume, chapter, scene, or time point;
- key characters;
- key locations;
- current plot objective;
- constraints: who cannot appear, who does not know what, which reveal is forbidden;
- evidence types needed: character state, timeline, world rules, style samples, foreshadowing state.

Good query:

```text
/mixcontext After Chapter 47, once Lin Zhao finds the tunnel beneath the Gray Tower, what are the confirmed relationships, current states, unresolved threads, and forbidden reveals involving Lin Zhao, Shen Heng, the Gray Tower, the Inner Court, and Lin Zhao's teacher? Return only canon context useful for writing Chapter 48.
```

Bad query:

```text
/mix Continue Chapter 48.
```

### 2.4 Required retrieval groups

Before a formal continuation, run at least these six retrieval groups:

1. **Adjacent plot**: previous ending, current timeline, immediate hook
2. **Character states**: physical state, emotional state, relationships, goals, knowledge boundaries
3. **Location and world rules**: scene location, organization rules, power system, taboos
4. **Arcs and foreshadowing**: active threads, unresolved clues, forbidden early reveals
5. **Style samples**: 2–5 recent or similar scenes for POV, dialogue rhythm, description density
6. **Negative constraints**: what cannot appear, cannot be known, cannot be solved, or cannot be rewritten

---

## 3. Standard workflow

### Step 1: Parse the user brief

Convert the user's natural-language request into structured YAML. Use `skills/en-US/prompts/01_brief_parser.md`.

Prefer reasonable defaults instead of excessive questions. Ask only when one of these is missing and cannot be inferred:

- the continuation position is completely unknown;
- the user requests a canon rewrite but does not say whether AU/non-canon is allowed;
- the output form is unclear and materially changes the task, such as outline versus prose.

### Step 2: Create the retrieval plan

Use `skills/en-US/prompts/02_retrieval_planner.md` to create a multi-query LightRAG retrieval plan.

Each query must include:

- `query_id`
- `mode`
- `query`
- `purpose`
- `must_have_evidence`
- `token_budget`

### Step 3: Retrieve from LightRAG

Use the project's LightRAG adapter. The adapter should implement:

```python
def retrieve_context(
    query: str,
    mode: str = "mix",
    only_context: bool = True,
    top_k: int | None = None,
    max_total_tokens: int | None = None,
) -> RetrievalResult:
    ...
```

Each retrieval result should preserve, when available:

- `source_id` / `reference_id`
- `file_path` / `chapter_id` / `scene_id`
- `entities`
- `relationships`
- `chunks`
- confidence or relevance score

### Step 4: Build the Canon Context Pack

Compress retrieval results into a `Canon Context Pack`. Use `skills/en-US/prompts/03_context_pack_builder.md`.

The pack must distinguish:

- `confirmed_facts`: supported by canon evidence
- `inferred_facts`: inferred from evidence but not stated directly
- `uncertain_facts`: conflicting or insufficient evidence
- `hard_constraints`: must never be violated
- `soft_constraints`: should be followed when possible
- `open_threads`: unresolved plot or foreshadowing threads
- `style_pack`: prose and voice constraints

### Step 5: Generate outline first

Use `skills/en-US/prompts/04_outline_writer.md`.

Each scene in the outline must contain:

- `scene_goal`
- conflict
- information gain
- character-state change
- foreshadowing move
- canon risk
- forbidden moves

### Step 6: Audit the outline

Use `skills/en-US/prompts/05_outline_auditor.md`.

If there is any high-severity issue, revise the outline before writing prose.

### Step 7: Write one scene at a time

Use `skills/en-US/prompts/06_scene_writer.md`.

Default to one scene per generation. Do not generate the full chapter unless the user explicitly asks for it.

The scene must:

- write only the target scene;
- avoid later-scene spoilers;
- stay within the approved outline;
- avoid unsupported high-risk canon;
- respect character knowledge boundaries;
- preserve confirmed facts.

### Step 8: Audit the scene draft

Use `skills/en-US/prompts/07_scene_auditor.md`.

Check for:

- canon conflicts;
- timeline conflicts;
- character knowledge violations;
- character voice drift;
- world-rule violations;
- premature foreshadowing reveals;
- new facts that require later ingestion.

### Step 9: Perform targeted revision

Use `skills/en-US/prompts/08_revision.md`.

Fix audit issues without rewriting already-valid sections.

### Step 10: Extract delta cards

After user approval, use `skills/en-US/prompts/09_delta_extractor.md` to extract:

- scene card
- character-state delta
- relationship delta
- location delta
- object delta
- arc delta
- new constraints

These cards should enter a human-approval queue before they are written back into LightRAG.

---

## 4. Output protocol

### 4.1 Before prose generation

Before writing prose, output a compact plan:

```yaml
continuation_plan:
  target: "Chapter 48 / Scene 1"
  retrieval_status: "completed"
  canon_risks:
    - "Shen Heng cannot appear directly."
    - "Whether the teacher is involved with the Inner Court is still unconfirmed."
  next_action: "Generate chapter outline."
```

### 4.2 Prose output

Prose output should contain prose only. If a warning is absolutely necessary, place a very short `Note` before the prose.

```text
[Chapter 48 · Scene One]

Prose...
```

### 4.3 Audit output

Audits must be structured:

```yaml
audit_report:
  status: "pass | needs_revision | blocked"
  issues:
    - severity: "high"
      type: "timeline_conflict"
      quote: "problematic sentence"
      problem: "why it conflicts"
      evidence: "evidence from Canon Context Pack"
      fix_strategy: "how to fix it"
```

### 4.4 Delta output

```yaml
delta_package:
  canon_status: "pending_human_approval"
  scene_cards: []
  entity_deltas: []
  arc_deltas: []
  new_constraints: []
```

---

## 5. Quality red lines

Pause writing and switch to audit or clarification when any of the following occurs:

- retrieval cannot find nearby target-chapter context;
- retrieval results conflict on a main-plot or character-state matter;
- the user asks to kill, resurrect, or betray a key character without canon support;
- the continuation requires revealing a main mystery but the truth is not in LightRAG;
- the current scene requires a character to use an ability whose rules are unclear;
- generated text introduces a major fact that cannot be safely written back.

---

## 6. Default parameters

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
  language: "en-US"
  unit: "scene"
  scene_length_words: [800, 1600]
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

## 7. LightRAG adapter contract

When using LightRAG Core:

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

When using LightRAG Server or Ollama-compatible chat:

```text
/mixcontext query text
/localcontext query text
/globalcontext query text
```

When using HTTP, wrap the endpoint behind one project-level function so the writing model does not depend on endpoint details:

```python
def retrieve_context(query, mode="mix", only_context=True, **kwargs):
    ...
```

Normalize results to:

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

## 8. Failure handling

### 8.1 Insufficient retrieval

Do not force prose. Output:

```yaml
blocked:
  reason: "Missing Chapter 47 ending and current character states."
  needed_queries:
    - "Chapter 47 ending Lin Zhao Shen Heng Gray Tower current state"
  safe_next_step: "Add recent chapters, or permit a limited non-canon draft."
```

### 8.2 Canon conflict

Explain the conflict and propose alternatives:

```yaml
canon_conflict:
  user_request: "Make Shen Heng appear publicly in this chapter."
  conflict: "Canon shows Shen Heng is missing, and this volume's suspense depends on his disappearance."
  alternatives:
    - "Let Lin Zhao discover an old item left by Shen Heng."
    - "Let a figure resembling Shen Heng appear without confirming the identity."
```

### 8.3 Style drift

Retrieve fresh style samples with `naivecontext` from recent similar scenes, rebuild the `style_pack`, then revise.

---

## 9. Human approval points

Recommend user approval for:

- chapter outline;
- high-risk new setting details;
- major character-state changes;
- main-arc foreshadowing payoff;
- prose before it enters canon;
- delta cards before ingestion.

When the user explicitly asks for a one-pass draft, skip intermediate approval and mark the result as `draft`, not canon.

---

## 10. Minimum execution checklist

Every continuation should complete at least:

```text
[ ] Parse user brief
[ ] Retrieve adjacent plot from LightRAG
[ ] Retrieve character states from LightRAG
[ ] Retrieve world rules and locations from LightRAG
[ ] Retrieve arcs, foreshadowing, and forbidden reveals from LightRAG
[ ] Build Canon Context Pack
[ ] Generate outline
[ ] Audit outline
[ ] Write scene by scene
[ ] Audit scene draft
[ ] Revise scene draft
[ ] Extract delta package
```
