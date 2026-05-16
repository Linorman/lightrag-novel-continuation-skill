---
name: lightrag-novel-continuation
description: Continue, outline, revise, audit, and maintain long-form serial fiction with an existing LightRAG knowledge base. Use for canon-safe novel continuation, chapter or scene planning, Scene Contracts, claim audits, continuity audits, style-profile preservation, foreshadowing control, and approved delta-card extraction.
---

# LightRAG Novel Continuation

Use this skill to continue a long-form fiction project from an existing LightRAG knowledge base without damaging canon, timeline, character state, world rules, voice, or foreshadowing.

This is a canon-safety workflow, not a direct writing prompt. Treat LightRAG as one evidence layer, and treat the chapter manifest, canon cards, Style Profile, and Scene Contract as hard writing boundaries.

## Resource Map

Load only the resources needed for the current step.

- `config/defaults.yaml`: retrieval, writing, audit, and revision defaults.
- `scripts/lightrag_adapter.py`: reusable Python adapter for LightRAG Core, HTTP APIs, and copied chat/context results.
- `prompts/00_context_capsule_builder.md`: compress stable, global, frequently used canon into a Canon Capsule that is included in every writing run.
- `prompts/01_brief_parser.md`: turn the user request into a structured brief.
- `prompts/02_retrieval_planner.md`: build a multi-query LightRAG retrieval plan.
- `prompts/03_context_pack_builder.md`: merge manifest, canon cards, Style Profile, retrieval results, and the user brief into a Canon Context Pack.
- `prompts/04_style_profile_builder.md`: build a scene-type-specific Style Profile from adjacent or similar source samples.
- `prompts/05_story_blueprint_writer.md`: design evidence-bounded scene beats, value shift, information release, and pacing before the Scene Contract.
- `prompts/05_scene_contract_writer.md`: write a bounded Scene Contract.
- `prompts/06_contract_auditor.md`: audit the Scene Contract before prose.
- `prompts/07_scene_writer.md`: write one approved scene inside the contract.
- `prompts/08_claim_auditor.md`: audit factual claims only.
- `prompts/09_continuity_auditor.md`: audit timeline, state, knowledge, causality, and active-thread continuity.
- `prompts/10_style_auditor.md`: audit prose against the Style Profile only.
- `prompts/11_revision.md`: revise only audit-targeted issues without adding new facts.
- `prompts/12_delta_extractor.md`: extract user-approved delta cards for human-reviewed writeback.
- `schemas/manifest.schema.yaml`, `schemas/context_capsule.schema.yaml`, `schemas/canon_card.schema.yaml`, `schemas/style_profile.schema.yaml`, `schemas/context_pack.schema.yaml`, `schemas/story_blueprint.schema.yaml`, `schemas/scene_contract.schema.yaml`, `schemas/claim_audit.schema.yaml`, `schemas/continuity_audit.schema.yaml`, `schemas/style_audit.schema.yaml`, `schemas/delta_package.schema.yaml`: validate artifacts before handing them to the next step.
- `examples/lightrag_adapter_contract.md`: read when no project adapter contract is available.
- `examples/runbook.md`: read for an end-to-end example.

## Tool Scripts

Prefer the bundled scripts for deterministic preparation and audits before asking the model to infer structure by hand.

- `scripts/split_novel.py`: split cleaned source text into `manifest.yaml` and `chapters/*.md` with stable line refs.
- `scripts/build_canon_cards.py`: create evidence-safe draft canon card files from split chapters; these are `draft` until human or model extraction confirms facts.
- `scripts/build_context_capsule.py`: build a compact reusable Canon Capsule from confirmed canon cards for every writing run.
- `scripts/build_style_profiles.py`: build scene-type Style Profile artifacts from adjacent or similar chapter samples.
- `scripts/retrieve_context_pack.py`: merge brief, manifest, canon cards, Style Profile, and normalized retrieval results into a Canon Context Pack.
- `scripts/audit_draft_claims.py`: run deterministic high-risk claim and creative-budget checks before or alongside the model Claim Audit.
- `scripts/audit_style.py`: run deterministic taboo phrase, POV, and genre-voice checks before or alongside the model Style Audit.
- `scripts/merge_scenes.py`: merge approved per-scene final prose files into a single chapter/article manuscript.
- `scripts/lightrag_adapter.py`: normalize LightRAG Core, HTTP, or copied `/mixcontext` results.

## Operating Modes

Choose the smallest workflow that satisfies the user request.

| User request | Required workflow |
|---|---|
| Continue a chapter or write the next scene | Brief -> locate continuation point -> load Canon Capsule + manifest/cards -> Style Profile -> retrieval plan -> retrieval -> Canon Context Pack -> Story Blueprint -> Scene Contract -> contract audit -> scene draft -> claim audit -> continuity audit -> style audit -> targeted revision |
| Create only a scene plan | Brief -> locate continuation point -> load Canon Capsule + manifest/cards -> Style Profile -> retrieval -> Canon Context Pack -> Story Blueprint -> Scene Contract -> contract audit |
| Audit an existing draft | Brief -> retrieve/check evidence for the draft -> Canon Context Pack -> claim audit -> continuity audit -> style audit |
| Revise an existing draft | Audit first unless valid claim, continuity, and style audits are provided -> targeted revision -> rerun affected audits |
| Extract cards for LightRAG writeback | Use only user-approved prose -> delta extractor -> human approval queue |
| User asks for a quick one-pass draft | Still locate context and build a compact context pack internally; label output as draft, not canon-safe continuation |

Ask a clarifying question only when the missing detail materially changes the task and cannot be inferred:

- the continuation position is unknown;
- the user asks for canon rewrite but does not say whether AU/non-canon is allowed;
- output form is ambiguous between scene contract, prose, audit, revision, or delta extraction;
- no LightRAG adapter, endpoint, copied context, manifest, or canon cards are available.

## Hard Gates

Do not write canon-safe prose until all gates pass:

1. Continuation point is located in the manifest or supplied source context.
2. Canon Capsule is loaded; if absent, build it from confirmed canon cards or explicitly mark it missing/partial.
3. Adjacent chapter text or canon cards are loaded.
4. Main character states and knowledge boundaries are explicit.
5. A scene-type-appropriate Style Profile exists.
6. Canon Context Pack has `readiness.status: ready`.
7. Story Blueprint defines the scene value shift, pressure source, information release plan, and forbidden story moves.
8. Scene Contract has no unsupported high-risk evidence dependency and carries the Story Blueprint forward.
9. Contract Audit approves the contract for writing.
10. Draft prose passes Claim Audit, Continuity Audit, and Style Audit, or is revised and re-audited.

If a gate fails, retrieve more evidence, build missing cards/profile artifacts, ask for the missing continuation point, or output an explicitly labeled non-canon draft only if the user permits it.

## Canon Rules

### Evidence Priority

When facts conflict, decide in this order:

1. Confirmed source text, chapter manifest, and approved canon cards.
2. High-confidence LightRAG evidence with source references and chunk content.
3. The user's current brief.
4. Approved Scene Contract for this run.
5. Low-risk creative interpolation inside the contract's creative budget.

Never treat unapproved generated text as canon.

### Evidence Ledger and Creative Budget

Before writing, the Canon Context Pack must separate:

- `A_confirmed`: directly evidenced facts that may be used as canon.
- `B_inferred`: cautious inferences that may guide planning but must not be presented as new canon.
- `C_style`: style observations from source samples.
- `D_forbidden`: facts, reveals, actions, and tones that must not appear.
- `E_gaps`: missing facts that require retrieval, ambiguity, or `[NEEDS_CANON: ...]`.

Every Scene Contract must declare:

- `low_risk_allowed`: sensory details, blocking, weather, transient props, generic bystanders.
- `requires_evidence`: new motives, relationships, abilities, organizations, locations, lore, timeline movement.
- `forbidden_without_approval`: death, betrayal, romance confirmation, permanent injury, major reveal, power breakthrough, world-rule changes, and other high-risk facts.

Low-risk details must be reversible: deleting them must not change canon.

## Retrieval Rules

Do not ask LightRAG to write fiction directly. Retrieve context, normalize it, then write only after the evidence is compressed into a Canon Context Pack.

Prefer context-only retrieval:

- Open WebUI style: `/mixcontext`, `/localcontext`, `/globalcontext`, `/hybridcontext`, `/naivecontext`.
- LightRAG Core: `QueryParam(mode="mix", only_need_context=True)`.
- HTTP adapter: send `only_need_context: true`, `include_chunk_content: true`, and preserve normalized entities, relationships, chunks, references, scores, and raw context.

Required evidence coverage:

1. `adjacent_plot`: previous ending, current timeline, immediate hook.
2. `character_states`: physical state, emotional state, goals, relationships, resources, knowledge boundaries.
3. `location_world_rules`: current location, organization rules, powers, taboos, travel constraints.
4. `active_threads`: main arcs, side arcs, unresolved clues, foreshadowing state.
5. `style_samples`: 2-5 adjacent or similar scenes for the requested scene type.
6. `negative_constraints`: what cannot appear, cannot be known, cannot be solved, cannot be retconned.

If LightRAG returns no chunks and canon cards cannot substitute for the missing evidence, block writing or run targeted follow-up retrieval.

## Standard Workflow

### 1. Parse the Brief

Use `prompts/01_brief_parser.md`. Validate against `schemas/brief.schema.yaml`.

### 2. Locate the Continuation Point

Use a chapter manifest or user-supplied source context to identify the current chapter/scene boundary, previous chapter, next chapter, current timeline position, and immediate hook. If no manifest exists, ask for the location or build a provisional manifest before canon-safe writing.

### 3. Load Canon Capsule and Canon State

Load `canon_capsule.yaml`, adjacent chapter text, and canon cards. If the capsule is missing but confirmed canon cards exist, run `scripts/build_context_capsule.py` or use `prompts/00_context_capsule_builder.md`, then validate against `schemas/context_capsule.schema.yaml`. If cards are missing, run `scripts/build_canon_cards.py` first, then validate card shape with `schemas/canon_card.schema.yaml`. Character `knows` and `does_not_know` fields are hard constraints.

### 4. Plan and Run Retrieval

Use `prompts/02_retrieval_planner.md`. Retrieve only evidence and context, not prose. Normalize results with `scripts/lightrag_adapter.py`.

### 5. Build Style Profile

Use `scripts/build_style_profiles.py` or `prompts/04_style_profile_builder.md`. Validate against `schemas/style_profile.schema.yaml`. Build profiles by scene type; do not use a whole-book average when adjacent or similar scenes are available.

### 6. Build Canon Context Pack

Use `scripts/retrieve_context_pack.py` or `prompts/03_context_pack_builder.md`, and include the Canon Capsule in the Context Pack. Validate against `schemas/context_pack.schema.yaml`. Block if adjacent plot, main character state, knowledge boundaries, high-risk evidence, source refs, or Style Profile are missing.

### 7. Write the Story Blueprint

Use `prompts/05_story_blueprint_writer.md`. Validate against `schemas/story_blueprint.schema.yaml`. The blueprint must define scene value shift, beat sequence, information release, withheld secrets, and pacing plan. Do not proceed to contract while the blueprint is blocked.

### 8. Write and Audit the Scene Contract

Use `prompts/05_scene_contract_writer.md` to convert the Story Blueprint into evidence dependencies and creative budget, then use `prompts/06_contract_auditor.md`. Validate the contract with `schemas/scene_contract.schema.yaml`. Do not write prose if the contract audit is not `pass`.

### 9. Write One Scene

Use `prompts/07_scene_writer.md`. Write only the requested `scene_id`, inside the approved Scene Contract, with the approved Style Profile.

### 10. Run Separate Audits

Run all three audits:

- `scripts/audit_draft_claims.py` plus `prompts/08_claim_auditor.md` for factual support and creative-budget violations.
- `prompts/09_continuity_auditor.md` for state, timeline, causality, knowledge, and thread movement.
- `scripts/audit_style.py` plus `prompts/10_style_auditor.md` for Style Profile fidelity only.

### 11. Revise Targeted Issues

Use `prompts/11_revision.md`. Fix facts and continuity before style. If revision changes facts, rerun Claim Audit. If revision changes state movement, rerun Continuity Audit. If revision changes voice, rerun Style Audit.

### 12. Merge Final Scenes

Save each approved scene as its own `scene_<id>_final.md` file. For multi-scene outputs, run `scripts/merge_scenes.py` after the affected audits pass, producing a total chapter/article manuscript such as `chapter_048_final.md`. Deliver both the per-scene files and the merged total text.

### 13. Extract Delta Cards After Approval

Only after the user approves prose, use `prompts/12_delta_extractor.md`. Validate against `schemas/delta_package.schema.yaml`. Delta cards must remain `canon_status: pending_human_approval` until a human confirms ingestion.

## Output Protocol

For planning and audit steps, output structured YAML unless the user asks for another format. For prose, output prose only. For multi-scene requests, deliver both the per-scene final prose and the merged total manuscript generated by `scripts/merge_scenes.py`. A short note is allowed only for a blocking canon issue.

For blockers, output:

```yaml
blocked:
  reason: "Missing adjacent chapter, main character knowledge boundary, or Style Profile."
  impact: "Cannot safely write a canon-safe Scene Contract."
  needed_evidence: []
  safe_next_step: "Provide recent chapters, run targeted retrieval, build missing cards/profile, or permit a non-canon exploratory draft."
```

For canon conflicts, output:

```yaml
canon_conflict:
  user_request: "..."
  conflict: "..."
  source_refs: []
  alternatives: []
```

## Minimum Checklist

```text
[ ] Parse brief
[ ] Locate continuation point
[ ] Load or build Canon Capsule
[ ] Load manifest or adjacent chapter text
[ ] Load canon cards
[ ] Plan retrieval
[ ] Retrieve LightRAG evidence with chunks/references
[ ] Build Style Profile
[ ] Build Canon Context Pack
[ ] Write Story Blueprint
[ ] Write Scene Contract
[ ] Audit Scene Contract
[ ] Write one scene
[ ] Run Claim Audit
[ ] Run Continuity Audit
[ ] Run Style Audit
[ ] Revise targeted issues
[ ] Rerun affected audits
[ ] Save per-scene final prose files
[ ] Merge scenes with merge_scenes.py into total article/chapter text
[ ] Extract delta package only after user approval
```
