---
name: lightrag-novel-continuation
description: Continue, outline, revise, audit, and maintain long-form serial fiction with an existing LightRAG knowledge base. Use for novel or web-novel continuation, chapter and scene planning, canon-safe drafting, continuity audits, style preservation, foreshadowing control, and extracting approved delta cards for later LightRAG ingestion.
---

# LightRAG Novel Continuation

Use this repository-level English skill entry to continue a long-form fiction project from an existing LightRAG knowledge base without damaging canon, timeline, character state, world rules, voice, or foreshadowing.

Treat LightRAG as a Canon Engine. Retrieve evidence first, compress it into a Canon Context Pack, then plan, write, audit, revise, and extract deltas.

## Resource Map

Load only the resources needed for the current step.

- `skills/en-US/config/defaults.yaml`: default retrieval, writing, and revision parameters.
- `scripts/lightrag_adapter.py`: reusable Python adapter for LightRAG Core, HTTP APIs, and copied chat/context results.
- `skills/en-US/prompts/01_brief_parser.md`: turn the user request into a structured brief.
- `skills/en-US/prompts/02_retrieval_planner.md`: build a multi-query LightRAG retrieval plan.
- `skills/en-US/prompts/03_context_pack_builder.md`: compress retrieval results into a Canon Context Pack.
- `skills/en-US/prompts/04_outline_writer.md`: produce a canon-aware chapter or scene outline.
- `skills/en-US/prompts/05_outline_auditor.md`: audit an outline before prose writing.
- `skills/en-US/prompts/06_scene_writer.md`: write one approved scene.
- `skills/en-US/prompts/07_scene_auditor.md`: audit one scene draft.
- `skills/en-US/prompts/08_revision.md`: revise only the issues found by audit.
- `skills/en-US/prompts/09_delta_extractor.md`: extract approved writeback cards.
- `skills/en-US/schemas/*.schema.yaml`: validate artifact shape before handing it to the next step.
- `skills/en-US/examples/lightrag_adapter_contract.md`: read when no project adapter contract is available.
- `skills/en-US/examples/runbook.md`: read for a concrete end-to-end example.

## Operating Modes

Choose the smallest workflow that satisfies the user request.

| User request | Required workflow |
|---|---|
| Continue a chapter or write the next scene | Brief -> retrieval plan -> retrieval -> Canon Context Pack -> outline -> outline audit -> scene draft -> scene audit -> revision |
| Create only an outline or plot plan | Brief -> retrieval plan -> retrieval -> Canon Context Pack -> outline -> outline audit |
| Audit an existing draft | Brief -> retrieval plan focused on the draft's claims -> retrieval -> Canon Context Pack -> scene or outline audit |
| Revise an existing draft | Audit first unless a valid audit report is provided -> targeted revision |
| Extract cards for LightRAG writeback | Use only user-approved prose -> delta extractor -> human approval queue |
| User asks for a quick one-pass draft | Still retrieve and build a compact context pack internally; label output as draft, not canon |

Ask a clarifying question only when the missing detail materially changes the task and cannot be inferred:

- continuation position is unknown;
- the user asks for canon rewrite but does not say whether AU/non-canon is allowed;
- output form is ambiguous between outline, prose, audit, or delta extraction;
- no LightRAG adapter, endpoint, or retrieved context is available.

## Canon Rules

### Evidence Priority

When facts conflict, decide in this order:

1. Confirmed source text and approved structured canon cards.
2. High-confidence LightRAG retrieval evidence with source references.
3. The user's current brief.
4. Approved outline for this run.
5. Low-risk creative interpolation.

Never treat unapproved generated text as canon.

### Evidence Classes

Classify every important fact in the Canon Context Pack.

- `confirmed_facts`: directly supported by source text or approved cards.
- `inferred_facts`: plausible but not directly stated; include basis and confidence.
- `uncertain_facts`: conflicting, stale, missing, or weak evidence.
- `hard_constraints`: rules that must not be violated.
- `soft_constraints`: preferences or patterns that should be preserved when possible.

If evidence is missing for a necessary high-risk item, mark it as `[NEEDS_CANON: ...]` or block instead of inventing.

### High-Risk Facts

Do not create these without canon support or explicit non-canon permission:

- protagonist origin, bloodline, destiny, or power-system rules;
- death, betrayal, resurrection, confirmed romance, pregnancy, or permanent injury of major characters;
- foundational world rules, historical truth, organization hierarchy, political structure, or cosmology;
- main mystery answers, final antagonist identity, prophecy meaning, or major foreshadowing payoff;
- core-motivation reversal, secret allegiance, or moral alignment flip for an established character.

Low-risk details are allowed when they do not alter canon: sensory texture, incidental movement, weather, temporary passersby, non-critical objects, and minor blocking.

## Retrieval Rules

### Separate Retrieval From Creation

Do not ask LightRAG to write fiction directly.

Bad:

```text
/mix Continue Chapter 48.
```

Good:

```text
/mixcontext After Chapter 47, what are the confirmed states, unresolved threads, forbidden reveals, and style constraints involving Lin Zhao, Shen Heng, the Gray Tower, and the Inner Court leak?
```

Write only after retrieval results have been compressed into a Canon Context Pack.

### Query Mode Selection

| Task | Recommended mode | Purpose |
|---|---|---|
| Concrete character, object, place, faction, ability | `local` / `localcontext` | Entity facts and direct relationships |
| Arc, theme, faction map, foreshadowing network | `global` / `globalcontext` | High-level narrative structure |
| Character detail plus broader arc context | `hybrid` / `hybridcontext` | Combined local and global evidence |
| Knowledge graph plus source chunks | `mix` / `mixcontext` | Default before continuation work |
| Adjacent prose, voice, rhythm, recent scene style | `naive` / `naivecontext` | Text-similarity retrieval |
| No knowledge base | `bypass` | Use only if the user explicitly disables retrieval |

Prefer context-only retrieval:

- Open WebUI style: `/mixcontext`, `/localcontext`, `/globalcontext`, `/hybridcontext`, `/naivecontext`.
- LightRAG Core: `QueryParam(mode="mix", only_need_context=True)`.
- HTTP adapters: return normalized entities, relationships, chunks, references, scores, and raw context.

### Required Retrieval Coverage

Before formal continuation, retrieve enough evidence for these groups:

1. `adjacent_plot`: previous ending, current timeline, immediate hook.
2. `character_states`: physical state, emotional state, goals, relationships, resources, knowledge boundaries.
3. `location_world_rules`: current location, organization rules, powers, taboos, travel constraints.
4. `active_threads`: main arcs, side arcs, unresolved clues, foreshadowing state.
5. `style_samples`: 2-5 recent or similar scenes for POV, narration distance, dialogue rhythm, description density.
6. `negative_constraints`: what cannot appear, cannot be known, cannot be solved, cannot be retconned.

If retrieval is noisy, split queries by entity, location, thread, and style. If retrieval is incomplete, record `context_gaps` and run targeted follow-up queries before writing.

## Standard Workflow

### 1. Parse the Brief

Use `skills/en-US/prompts/01_brief_parser.md`. Produce a `brief` artifact and validate it against `skills/en-US/schemas/brief.schema.yaml`.

Prefer reasonable defaults. For prose requests, still create an internal outline before drafting unless the user explicitly forbids planning.

### 2. Plan Retrieval

Use `skills/en-US/prompts/02_retrieval_planner.md`. Produce `retrieval_plan` with specific queries, modes, required evidence, token budgets, and stop conditions. Validate against `skills/en-US/schemas/retrieval_plan.schema.yaml`.

Every query should include continuation position, key characters, locations, plot objective, forbidden reveals, knowledge boundaries, and evidence type.

### 3. Retrieve From LightRAG

Use the project's adapter. If there is no adapter, read `skills/en-US/examples/lightrag_adapter_contract.md` and ask for the available interface or use user-supplied retrieval text.

Normalize each result:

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

Preserve source references. Do not quote long passages unless the user asks for evidence.

### 4. Build the Canon Context Pack

Use `skills/en-US/prompts/03_context_pack_builder.md`. Validate against `skills/en-US/schemas/context_pack.schema.yaml`.

The pack is the contract for all later writing. Keep it dense. Include:

- retrieval coverage and gaps;
- timeline and current scene boundary;
- confirmed facts, inferred facts, uncertain facts;
- character states and knowledge boundaries;
- hard and soft constraints;
- active threads and allowed movement;
- style pack and taboo style moves;
- source index for later audits.

Block when high-impact gaps remain.

### 5. Write and Audit the Outline

Use `skills/en-US/prompts/04_outline_writer.md`, then `skills/en-US/prompts/05_outline_auditor.md`. Validate outline shape against `skills/en-US/schemas/outline.schema.yaml` and audit shape against `skills/en-US/schemas/audit.schema.yaml`.

The outline must be scene-based. Each scene needs:

- scene goal;
- external and internal conflict;
- one main information gain;
- character and relationship state movement;
- foreshadowing move;
- canon risk;
- forbidden moves;
- exit hook.

If the outline audit has any high-severity issue, revise the outline before prose.

### 6. Write One Scene

Use `skills/en-US/prompts/06_scene_writer.md`. Write only the requested `scene_id`.

The scene must:

- obey hard constraints;
- preserve knowledge boundaries;
- avoid high-risk unsupported facts;
- follow the approved outline;
- avoid spoilers for later scenes;
- match the `style_pack`;
- end on the approved exit hook.

If a needed fact is unavailable, use `[NEEDS_CANON: ...]` rather than filling it in.

### 7. Audit and Revise the Scene

Use `skills/en-US/prompts/07_scene_auditor.md`. If status is `needs_revision`, use `skills/en-US/prompts/08_revision.md`.

Revision is targeted:

- fix high and medium issues by default;
- leave valid prose intact;
- do not change approved plot structure;
- resolve knowledge-boundary issues with suspicion, partial observation, or ambiguity instead of direct knowledge.

Repeat audit after revision when the changes affect canon, timeline, or character knowledge.

### 8. Extract Delta Cards After Approval

Use `skills/en-US/prompts/09_delta_extractor.md` only after the user approves prose. Validate against `skills/en-US/schemas/delta_package.schema.yaml`.

Delta cards are not automatically canon. Mark:

```yaml
canon_status: "pending_human_approval"
```

Extract only explicit changes from approved prose. Do not treat dreams, lies, metaphors, rumors, or misunderstandings as confirmed facts unless the text confirms them.

## Output Protocol

For planning and audit steps, output structured YAML unless the user asks for another format.

Before prose, provide a compact plan:

```yaml
continuation_plan:
  target: "Chapter 48 / Scene 1"
  retrieval_status: "completed"
  canon_risks:
    - "Shen Heng cannot appear directly."
    - "The teacher's involvement with the Inner Court is unconfirmed."
  next_action: "Generate chapter outline."
```

For prose, output prose only. A short note is allowed only for a blocking canon issue.

For blockers, output:

```yaml
blocked:
  reason: "Missing Chapter 47 ending and current character states."
  impact: "Cannot safely determine the scene entry state."
  needed_evidence:
    - "Chapter 47 ending"
    - "Lin Zhao and Shen Heng current states"
  safe_next_step: "Provide recent chapters, run the listed retrieval queries, or permit a non-canon exploratory draft."
```

For canon conflicts, output:

```yaml
canon_conflict:
  user_request: "Make Shen Heng appear publicly in this chapter."
  conflict: "Retrieved canon shows Shen Heng is missing, and this volume's suspense depends on that absence."
  source_refs: []
  alternatives:
    - "Let Lin Zhao find an old item left by Shen Heng."
    - "Show a figure resembling Shen Heng without confirming identity."
```

## Quality Gates

Pause and switch to retrieval, audit, or clarification when:

- target-chapter context cannot be found;
- retrieval conflicts on a main plot, timeline, or character-state issue;
- a character would know information they have not learned;
- a requested event kills, resurrects, betrays, or permanently changes a key character without evidence;
- a main mystery payoff is required but not present in canon;
- ability, organization, travel, or world-rule mechanics are unclear;
- generated prose introduces a high-risk fact that cannot be safely written back.

## Minimum Checklist

For a standard continuation, complete:

```text
[ ] Parse brief
[ ] Plan retrieval
[ ] Retrieve adjacent plot
[ ] Retrieve character states
[ ] Retrieve location and world rules
[ ] Retrieve arcs, foreshadowing, and forbidden reveals
[ ] Retrieve style samples
[ ] Build Canon Context Pack
[ ] Generate outline
[ ] Audit outline
[ ] Write one scene
[ ] Audit scene
[ ] Revise scene if needed
[ ] Extract delta package after user approval
```
