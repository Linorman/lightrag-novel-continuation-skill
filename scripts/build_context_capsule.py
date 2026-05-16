from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import dump_data, load_data, short_excerpt, unwrap_named_artifact
except ImportError:  # pragma: no cover
    from novel_tool_utils import dump_data, load_data, short_excerpt, unwrap_named_artifact


def build_context_capsule(
    canon_cards_dir: str | Path,
    output_path: str | Path,
    *,
    capsule_id: str = "canon:global:v1",
    max_items_per_section: int = 8,
    max_chars_per_item: int = 80,
) -> dict[str, Any]:
    cards = _load_confirmed_cards(canon_cards_dir)
    source_refs = _unique(ref for card in cards for ref in (card.get("source_refs") or []))

    capsule = {
        "canon_capsule": {
            "capsule_id": capsule_id,
            "status": "ready" if cards else "partial",
            "scope": {
                "source": "confirmed canon cards",
                "card_count": len(cards),
            },
            "story_so_far": _limit_items(
                [card.get("summary", "") for card in cards if card.get("summary")],
                max_items_per_section,
                max_chars_per_item,
            ),
            "worldview": _limit_items(_world_rules(cards), max_items_per_section, max_chars_per_item),
            "major_characters": _major_characters(cards, max_items_per_section, max_chars_per_item),
            "standing_forbidden": _limit_items(_forbidden(cards), max_items_per_section, max_chars_per_item),
            "open_threads": _limit_items(_open_threads(cards), max_items_per_section, max_chars_per_item),
            "style_reminders": [],
            "source_refs": source_refs[: max_items_per_section * 2],
            "compression_policy": {
                "max_items_per_section": max_items_per_section,
                "max_chars_per_item": max_chars_per_item,
                "refresh_when": "Regenerate after confirmed canon cards, world rules, major character states, or approved delta cards change.",
            },
        }
    }
    dump_data(capsule, output_path)
    return capsule


def _load_confirmed_cards(canon_cards_dir: str | Path) -> list[dict[str, Any]]:
    cards = []
    for path in sorted(Path(canon_cards_dir).glob("*.yaml")):
        card = unwrap_named_artifact(load_data(path), "canon_card")
        if card.get("canon_status") == "confirmed":
            cards.append(card)
    return cards


def _world_rules(cards: list[dict[str, Any]]) -> list[str]:
    rules = []
    for card in cards:
        for item in card.get("world_rules", []) or []:
            if isinstance(item, dict):
                rules.append(str(item.get("rule") or item.get("description") or item))
            else:
                rules.append(str(item))
    return _unique(rules)


def _forbidden(cards: list[dict[str, Any]]) -> list[str]:
    return _unique(item for card in cards for item in (card.get("forbidden_reveals") or []))


def _open_threads(cards: list[dict[str, Any]]) -> list[str]:
    threads = []
    for card in cards:
        for item in card.get("active_threads", []) or []:
            if isinstance(item, dict):
                text = item.get("description") or item.get("thread") or item.get("thread_id") or item
            else:
                text = item
            threads.append(str(text))
    return _unique(threads)


def _major_characters(
    cards: list[dict[str, Any]],
    max_items_per_section: int,
    max_chars_per_item: int,
) -> list[dict[str, Any]]:
    merged: dict[str, dict[str, list[str]]] = {}
    for card in cards:
        for name, state in (card.get("character_states") or {}).items():
            target = merged.setdefault(str(name), {"goals": [], "knows": [], "does_not_know": []})
            if isinstance(state, dict):
                for key in target:
                    target[key].extend(str(item) for item in (state.get(key) or []) if item)

    characters = []
    for name, state in sorted(merged.items()):
        characters.append(
            {
                "name": name,
                "goals": _limit_items(state["goals"], 3, max_chars_per_item),
                "knows": _limit_items(state["knows"], 4, max_chars_per_item),
                "does_not_know": _limit_items(state["does_not_know"], 4, max_chars_per_item),
            }
        )
    return characters[:max_items_per_section]


def _limit_items(items: list[str], limit: int, char_limit: int) -> list[str]:
    return [short_excerpt(item, char_limit) for item in _unique(items)[:limit] if item]


def _unique(items: Any) -> list[str]:
    seen = set()
    unique = []
    for item in items:
        text = str(item).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        unique.append(text)
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a compact reusable canon capsule from confirmed canon cards.")
    parser.add_argument("canon_cards_dir")
    parser.add_argument("output")
    parser.add_argument("--capsule-id", default="canon:global:v1")
    parser.add_argument("--max-items-per-section", type=int, default=8)
    parser.add_argument("--max-chars-per-item", type=int, default=80)
    args = parser.parse_args()
    build_context_capsule(
        args.canon_cards_dir,
        args.output,
        capsule_id=args.capsule_id,
        max_items_per_section=args.max_items_per_section,
        max_chars_per_item=args.max_chars_per_item,
    )
    print(args.output)


if __name__ == "__main__":
    main()
