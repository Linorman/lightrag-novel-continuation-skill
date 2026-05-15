# Runbook: One Standard Continuation

## User request

```text
Continue Chapter 48 after the ending of Chapter 47. Lin Zhao follows the tunnel under the Gray Tower to investigate where Shen Heng was taken. Shen Heng must not appear directly. Make the atmosphere oppressive.
```

## Execution order

1. Parse the brief with `prompts/01_brief_parser.md`.
2. Validate the brief against `schemas/brief.schema.yaml`.
3. Locate Chapter 47 and Chapter 48 in the manifest. If no manifest exists, run `scripts/split_novel.py` on the cleaned source text first.
4. Load adjacent chapter text and canon cards. If cards are missing, run `scripts/build_canon_cards.py`, then confirm Lin Zhao's and Shen Heng's `knows` / `does_not_know` boundaries.
5. Generate the retrieval plan with `prompts/02_retrieval_planner.md`.
6. Validate the plan against `schemas/retrieval_plan.schema.yaml`.
7. Query LightRAG through `scripts/lightrag_adapter.py`:
   - `R01_adjacent_plot`: `/mixcontext` for Chapter 47 ending and immediate hook.
   - `R02_character_states`: `/localcontext` for Lin Zhao, Shen Heng, the teacher, and the Gray Tower.
   - `R03_location_world_rules`: `/localcontext` for the tunnel, Gray Tower rules, and movement constraints.
   - `R04_active_threads`: `/globalcontext` for Inner Court leak and main-arc foreshadowing.
   - `R05_style_samples`: `/naivecontext` for recent investigation-scene style.
   - `R06_negative_constraints`: `/mixcontext` for forbidden appearances, forbidden reveals, and unresolved mysteries.
8. Preserve each normalized `query_id`, `source_ref`, chunk content, and `metadata` in `retrieval_results`.
9. Build Style Profile with `scripts/build_style_profiles.py` or `prompts/04_style_profile_builder.md`, then validate against `schemas/style_profile.schema.yaml`.
10. Build Canon Context Pack with `scripts/retrieve_context_pack.py` or `prompts/03_context_pack_builder.md`.
11. Validate the pack against `schemas/context_pack.schema.yaml`.
12. Confirm `evidence_ledger`, `style_profile`, character knowledge boundaries, and high-impact `context_gaps` are explicit.
13. If `readiness.status` or `scene_contract_readiness.status` is not `ready`, run targeted follow-up retrieval or block.
14. Write Scene Contract with `prompts/05_scene_contract_writer.md`.
15. Audit the contract with `prompts/06_contract_auditor.md`; revise the contract if high or medium issues appear.
16. Write S01 with `prompts/07_scene_writer.md`.
17. Run deterministic claim pre-audit with `scripts/audit_draft_claims.py`, then run Claim Audit with `prompts/08_claim_auditor.md`.
18. Run Continuity Audit with `prompts/09_continuity_auditor.md`.
19. Run deterministic style pre-audit with `scripts/audit_style.py`, then run Style Audit with `prompts/10_style_auditor.md`.
20. Revise S01 with `prompts/11_revision.md` if needed, then rerun affected audits.
21. Repeat the contract/write/audit/revise loop for each requested scene and save `scene_<id>_final.md`.
22. Merge all final scene files with `scripts/merge_scenes.py`, producing `chapter_48_final.md` or another total manuscript file.
23. After user approval, extract writeback cards with `prompts/12_delta_extractor.md`.
24. Keep the delta package in a human approval queue before LightRAG ingestion.

## Expected artifacts

- `brief.yaml`
- `retrieval_plan.yaml`
- `retrieval_results/*.yaml`
- `style_profile.yaml`
- `canon_context_pack.yaml`
- `scene_contract.yaml`
- `contract_audit.yaml`
- `scene_S01_draft.md`
- `claim_audit.yaml`
- `continuity_audit.yaml`
- `style_audit.yaml`
- `scene_S01_final.md`
- `scene_S02_final.md`
- `chapter_48_final.md`
- `delta_package.yaml`

## Blocker examples

- Adjacent chapter ending is missing.
- Retrieval disagrees on where Lin Zhao is at the scene start.
- Shen Heng direct appearance is requested but canon requires his absence.
- The scene needs a power-system rule that is not in retrieved canon.
- Style samples are too thin to build a usable `style_fingerprint`.
- A Scene Contract's information gain depends on a missing or inferred-only fact.
- The draft introduces a high-risk fact that cannot be written back safely.
