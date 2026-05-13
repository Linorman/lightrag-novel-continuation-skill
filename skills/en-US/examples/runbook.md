# Runbook: One Standard Continuation

## User request

```text
Continue Chapter 48 after the ending of Chapter 47. Lin Zhao follows the tunnel under the Gray Tower to investigate where Shen Heng was taken. Shen Heng must not appear directly. Make the atmosphere oppressive.
```

## Execution order

1. Parse the brief with `prompts/01_brief_parser.md`.
2. Validate the brief against `schemas/brief.schema.yaml`.
3. Generate the retrieval plan with `prompts/02_retrieval_planner.md`.
4. Validate the plan against `schemas/retrieval_plan.schema.yaml`.
5. Query LightRAG through `scripts/lightrag_adapter.py`:
   - `R01_adjacent_plot`: `/mixcontext` for Chapter 47 ending and immediate hook.
   - `R02_character_states`: `/localcontext` for Lin Zhao, Shen Heng, the teacher, and the Gray Tower.
   - `R03_location_world_rules`: `/localcontext` for the tunnel, Gray Tower rules, and movement constraints.
   - `R04_active_threads`: `/globalcontext` for Inner Court leak and main-arc foreshadowing.
   - `R05_style_samples`: `/naivecontext` for recent investigation-scene style.
   - `R06_negative_constraints`: `/mixcontext` for forbidden appearances, forbidden reveals, and unresolved mysteries.
6. Preserve each normalized `query_id`, `source_ref`, and `metadata` in `retrieval_results`.
7. Build Canon Context Pack with `prompts/03_context_pack_builder.md`.
8. Validate the pack against `schemas/context_pack.schema.yaml`.
9. If `readiness.status` is not `ready`, run targeted follow-up retrieval or block.
10. Generate a 3-5 scene outline with `prompts/04_outline_writer.md`.
11. Audit the outline with `prompts/05_outline_auditor.md`.
12. Revise the outline if high or medium issues appear.
13. Write S01 with `prompts/06_scene_writer.md`.
14. Audit S01 with `prompts/07_scene_auditor.md`.
15. Revise S01 with `prompts/08_revision.md` if needed.
16. After user approval, extract writeback cards with `prompts/09_delta_extractor.md`.
17. Keep the delta package in a human approval queue before LightRAG ingestion.

## Expected artifacts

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

## Blocker examples

- Adjacent chapter ending is missing.
- Retrieval disagrees on where Lin Zhao is at the scene start.
- Shen Heng direct appearance is requested but canon requires his absence.
- The scene needs a power-system rule that is not in retrieved canon.
- The draft introduces a high-risk fact that cannot be written back safely.
