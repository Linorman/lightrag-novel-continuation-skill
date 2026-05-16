from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import dump_data, load_data, unwrap_named_artifact
except ImportError:  # pragma: no cover
    from novel_tool_utils import dump_data, load_data, unwrap_named_artifact


REQUIRED_COVERAGE = [
    "adjacent_plot",
    "character_states",
    "location_world_rules",
    "active_threads",
    "style_samples",
    "negative_constraints",
]


def build_context_pack(
    *,
    brief: dict[str, Any],
    manifest: dict[str, Any],
    canon_cards: list[dict[str, Any]],
    style_profile: dict[str, Any],
    retrieval_results: list[dict[str, Any]],
    canon_capsule: dict[str, Any] | None = None,
) -> dict[str, Any]:
    cards = [unwrap_named_artifact(card, "canon_card") for card in canon_cards]
    profile = unwrap_named_artifact(style_profile, "style_profile")
    capsule = _canon_capsule(canon_capsule)
    source_index = _source_index(retrieval_results, cards, profile)
    coverage = _coverage(retrieval_results)
    character_states = _merge_character_states(cards)
    evidence_ledger = _evidence_ledger(cards, profile)
    context_gaps = _context_gaps(manifest, cards, profile, retrieval_results, coverage)
    readiness = _readiness(context_gaps)

    pack = {
        "canon_context_pack": {
            "target": _target_from_brief(brief),
            "chapter_manifest": manifest,
            "canon_capsule": capsule,
            "canon_cards": cards,
            "style_profile": profile,
            "source_index": source_index,
            "retrieval_coverage": coverage,
            "current_timeline": _timeline(cards),
            "confirmed_facts": _confirmed_facts(cards),
            "inferred_facts": [],
            "uncertain_facts": _uncertain_facts(cards),
            "evidence_ledger": evidence_ledger,
            "character_states": character_states,
            "world_rules": _collect_list(cards, "world_rules"),
            "active_threads": _collect_list(cards, "active_threads"),
            "hard_constraints": _hard_constraints(cards),
            "soft_constraints": [],
            "style_pack": _style_pack(profile),
            "context_gaps": context_gaps,
            "readiness": readiness,
            "scene_contract_readiness": {
                "status": readiness["status"],
                "blockers": [gap["gap"] for gap in context_gaps if gap.get("blocks_writing")],
            },
        }
    }
    return pack


def build_context_pack_from_files(
    *,
    brief_path: str | Path,
    manifest_path: str | Path,
    canon_cards_dir: str | Path,
    style_profile_path: str | Path,
    retrieval_results_dir: str | Path,
    output_path: str | Path,
    canon_capsule_path: str | Path | None = None,
) -> dict[str, Any]:
    brief = load_data(brief_path)
    manifest = load_data(manifest_path)
    canon_cards = [load_data(path) for path in sorted(Path(canon_cards_dir).glob("*.yaml"))]
    style_profile = load_data(style_profile_path)
    retrieval_results = [load_data(path) for path in sorted(Path(retrieval_results_dir).glob("*.yaml"))]
    canon_capsule = load_data(canon_capsule_path) if canon_capsule_path else None
    pack = build_context_pack(
        brief=brief,
        manifest=manifest,
        canon_cards=canon_cards,
        style_profile=style_profile,
        retrieval_results=retrieval_results,
        canon_capsule=canon_capsule,
    )
    dump_data(pack, output_path)
    return pack


def _source_index(
    retrieval_results: list[dict[str, Any]],
    cards: list[dict[str, Any]],
    profile: dict[str, Any],
) -> list[dict[str, Any]]:
    index: list[dict[str, Any]] = []
    for result in retrieval_results:
        query_id = result.get("query_id", "R_custom")
        for chunk in result.get("chunks", []) or []:
            index.append(
                {
                    "source_ref": chunk.get("source_ref", f"{query_id}:chunk"),
                    "query_id": query_id,
                    "source_type": "chunk",
                    "title": chunk.get("title"),
                    "location": chunk.get("file_path") or chunk.get("chapter_id"),
                    "confidence": "high" if chunk.get("text") else "medium",
                }
            )
        for entity in result.get("entities", []) or []:
            index.append(
                {
                    "source_ref": entity.get("source_ref", f"{query_id}:entity:{entity.get('name', 'unknown')}"),
                    "query_id": query_id,
                    "source_type": "entity",
                    "title": entity.get("name"),
                    "location": None,
                    "confidence": "medium",
                }
            )
    for card in cards:
        for source_ref in card.get("source_refs", []) or []:
            index.append(
                {
                    "source_ref": source_ref,
                    "query_id": "canon_card",
                    "source_type": "card",
                    "title": card.get("chapter_id"),
                    "location": card.get("chapter_id"),
                    "confidence": "high" if card.get("canon_status") == "confirmed" else "medium",
                }
            )
    for source_ref in profile.get("source_refs", []) or []:
        index.append(
            {
                "source_ref": source_ref,
                "query_id": "style_profile",
                "source_type": "card",
                "title": profile.get("profile_id"),
                "location": None,
                "confidence": "medium",
            }
        )
    return index


def _canon_capsule(canon_capsule: dict[str, Any] | None) -> dict[str, Any]:
    if canon_capsule:
        return unwrap_named_artifact(canon_capsule, "canon_capsule")
    return {
        "capsule_id": "missing",
        "status": "missing",
        "scope": {},
        "story_so_far": [],
        "worldview": [],
        "major_characters": [],
        "standing_forbidden": [],
        "open_threads": [],
        "style_reminders": [],
        "source_refs": [],
        "compression_policy": {},
    }


def _coverage(retrieval_results: list[dict[str, Any]]) -> dict[str, str]:
    coverage = {group: "missing" for group in REQUIRED_COVERAGE}
    for result in retrieval_results:
        query_id = result.get("query_id", "")
        for group in REQUIRED_COVERAGE:
            if group in query_id:
                coverage[group] = "sufficient" if result.get("chunks") else "partial"
    return coverage


def _merge_character_states(cards: list[dict[str, Any]]) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for card in cards:
        for name, state in (card.get("character_states") or {}).items():
            merged[name] = state
    return merged


def _evidence_ledger(cards: list[dict[str, Any]], profile: dict[str, Any]) -> dict[str, Any]:
    confirmed = []
    forbidden = []
    for card in cards:
        if card.get("canon_status") == "confirmed" and card.get("summary"):
            confirmed.append({"claim": card["summary"], "source_refs": card.get("source_refs", [])})
        for item in card.get("forbidden_reveals", []) or []:
            forbidden.append({"forbidden_item": item, "reason": "From canon card.", "source_refs": card.get("source_refs", [])})
    return {
        "A_confirmed": confirmed,
        "B_inferred": [],
        "C_style": [
            {
                "observation": f"Use style profile {profile.get('profile_id', 'unknown')}.",
                "source_refs": profile.get("source_refs", []),
            }
        ],
        "D_forbidden": forbidden,
        "E_gaps": [],
    }


def _context_gaps(
    manifest: dict[str, Any],
    cards: list[dict[str, Any]],
    profile: dict[str, Any],
    retrieval_results: list[dict[str, Any]],
    coverage: dict[str, str],
) -> list[dict[str, Any]]:
    gaps: list[dict[str, Any]] = []
    if not manifest.get("chapters"):
        gaps.append(_gap("Chapter manifest has no chapters.", "high", "Build or provide manifest.", True))
    if not cards:
        gaps.append(_gap("No canon cards loaded.", "high", "Run build_canon_cards.py or provide approved cards.", True))
    if profile.get("status") == "blocked":
        gaps.append(_gap("Style Profile is blocked.", "high", "Run build_style_profiles.py with usable samples.", True))
    if not any(result.get("chunks") for result in retrieval_results) and not cards:
        gaps.append(_gap("LightRAG returned no chunks and no canon cards can substitute.", "high", "Run targeted retrieval with include_chunk_content.", True))
    if coverage.get("adjacent_plot") == "missing" and not cards:
        gaps.append(_gap("Adjacent plot coverage is missing.", "high", "Retrieve adjacent_plot or load adjacent canon cards.", True))
    return gaps


def _gap(gap: str, impact: str, suggested_query: str, blocks: bool) -> dict[str, Any]:
    return {"gap": gap, "impact": impact, "suggested_query": suggested_query, "blocks_writing": blocks}


def _readiness(context_gaps: list[dict[str, Any]]) -> dict[str, str]:
    blockers = [gap for gap in context_gaps if gap.get("blocks_writing")]
    if blockers:
        return {"status": "blocked", "reason": "; ".join(gap["gap"] for gap in blockers)}
    return {"status": "ready", "reason": "Required deterministic artifacts and retrieval evidence are present."}


def _target_from_brief(brief: dict[str, Any]) -> dict[str, Any]:
    return unwrap_named_artifact(brief, "brief").get("target", {}) if isinstance(brief, dict) else {}


def _timeline(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {"fact": card.get("timeline_position", ""), "source_refs": card.get("source_refs", [])}
        for card in cards
        if card.get("timeline_position")
    ]


def _confirmed_facts(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    facts = []
    for card in cards:
        if card.get("canon_status") == "confirmed" and card.get("summary"):
            facts.append({"fact": card["summary"], "type": "plot", "source_refs": card.get("source_refs", [])})
    return facts


def _uncertain_facts(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    facts = []
    for card in cards:
        facts.extend(card.get("uncertain_facts", []) or [])
    return facts


def _collect_list(cards: list[dict[str, Any]], key: str) -> list[Any]:
    values: list[Any] = []
    for card in cards:
        values.extend(card.get(key, []) or [])
    return values


def _hard_constraints(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    constraints = []
    for card in cards:
        for item in card.get("forbidden_reveals", []) or []:
            constraints.append({"constraint": item, "reason": "Forbidden reveal from canon card.", "source_refs": card.get("source_refs", [])})
    return constraints


def _style_pack(profile: dict[str, Any]) -> dict[str, Any]:
    return {
        "pov": (profile.get("voice") or {}).get("pov"),
        "narration_distance": (profile.get("voice") or {}).get("narration_distance"),
        "sentence_rhythm": (profile.get("rhythm") or {}).get("sentence_length_pattern"),
        "dialogue_style": (profile.get("dialogue") or {}).get("attribution_style"),
        "description_density": (profile.get("imagery") or {}).get("sensory_density"),
        "style_fingerprint": {
            "lexical_register": (profile.get("diction") or {}).get("lexical_register"),
            "imagery_patterns": (profile.get("imagery") or {}).get("common_imagery", []),
            "dialogue_habits": (profile.get("dialogue") or {}).get("speaker_habits", []),
            "pacing_pattern": (profile.get("rhythm") or {}).get("pacing_pattern"),
            "paragraph_shape": (profile.get("rhythm") or {}).get("paragraph_shape"),
            "emotional_temperature": (profile.get("humor_and_emotion") or {}).get("emotional_temperature"),
        },
        "taboo_style_moves": profile.get("taboo_style_moves", []),
        "style_examples_summary": [],
        "source_refs": profile.get("source_refs", []),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a Canon Context Pack from deterministic artifacts and retrieval results.")
    parser.add_argument("--brief", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--canon-cards-dir", required=True)
    parser.add_argument("--style-profile", required=True)
    parser.add_argument("--retrieval-results-dir", required=True)
    parser.add_argument("--canon-capsule")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    build_context_pack_from_files(
        brief_path=args.brief,
        manifest_path=args.manifest,
        canon_cards_dir=args.canon_cards_dir,
        style_profile_path=args.style_profile,
        retrieval_results_dir=args.retrieval_results_dir,
        canon_capsule_path=args.canon_capsule,
        output_path=args.output,
    )
    print(args.output)


if __name__ == "__main__":
    main()
