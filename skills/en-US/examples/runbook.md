# Runbook: One Standard Continuation

## Input

```text
Continue Chapter 48 after the ending of Chapter 47. Lin Zhao follows the tunnel under the Gray Tower to investigate where Shen Heng was taken. Shen Heng must not appear directly. Make the atmosphere oppressive.
```

## Execution order

1. Parse the brief with `prompts/01_brief_parser.md`.
2. Generate the retrieval plan with `prompts/02_retrieval_planner.md`.
3. Query LightRAG:
   - `/mixcontext` for adjacent plot
   - `/localcontext` for Lin Zhao, Shen Heng, the teacher, and the Gray Tower
   - `/globalcontext` for Inner Court leak and main-arc foreshadowing
   - `/naivecontext` for recent similar investigation-scene prose style
4. Build Canon Context Pack with `prompts/03_context_pack_builder.md`.
5. Generate a 3–5 scene outline with `prompts/04_outline_writer.md`.
6. Audit the outline with `prompts/05_outline_auditor.md`.
7. Write S01 with `prompts/06_scene_writer.md`.
8. Audit S01 with `prompts/07_scene_auditor.md`.
9. Revise S01 with `prompts/08_revision.md`.
10. After user approval, extract writeback cards with `prompts/09_delta_extractor.md`.

## Artifacts

- brief.yaml
- retrieval_plan.yaml
- canon_context_pack.yaml
- chapter_outline.yaml
- outline_audit.yaml
- scene_S01_draft.md
- scene_S01_audit.yaml
- scene_S01_final.md
- delta_package.yaml
