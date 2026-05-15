from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import dump_data, line_source_ref, load_data, nonempty_lines, read_text, short_excerpt
except ImportError:  # pragma: no cover
    from novel_tool_utils import dump_data, line_source_ref, load_data, nonempty_lines, read_text, short_excerpt


def build_canon_cards(
    manifest_path: str | Path,
    chapters_dir: str | Path,
    output_dir: str | Path,
) -> list[dict[str, Any]]:
    manifest = load_data(manifest_path)
    chapter_dir = Path(chapters_dir)
    out_dir = Path(output_dir)
    cards: list[dict[str, Any]] = []

    for chapter in manifest.get("chapters", []):
        chapter_text = read_text(chapter_dir / f"{chapter['chapter_id']}.md")
        lines = nonempty_lines(chapter_text)
        body = "\n".join(lines[1:] if lines and lines[0] == chapter.get("title") else lines)
        source_ref = line_source_ref(chapter)
        card = {
            "canon_card": {
                "chapter_id": chapter["chapter_id"],
                "summary": f"Draft evidence card from source text. Opening/closing evidence: {short_excerpt(body)}",
                "entry_state": "Needs confirmed extraction from this chapter and the previous canon card before canon use.",
                "exit_state": "Needs confirmed extraction from this chapter before serving as the next entry state.",
                "timeline_position": _timeline_position(chapter),
                "character_states": {},
                "active_threads": [],
                "world_rules": [],
                "forbidden_reveals": [],
                "uncertain_facts": [
                    {
                        "issue": "This draft card contains no confirmed model- or human-extracted state facts yet.",
                        "impact": "high",
                        "needs_user_or_canon_check": True,
                        "source_refs": [source_ref],
                    }
                ],
                "source_refs": [source_ref],
                "canon_status": "draft",
            }
        }
        dump_data(card, out_dir / f"{chapter['chapter_id']}.yaml")
        cards.append(card)

    return cards


def _timeline_position(chapter: dict[str, Any]) -> str:
    previous_id = chapter.get("previous_chapter_id") or "START"
    next_id = chapter.get("next_chapter_id") or "END"
    return f"After {previous_id}; before {next_id}."


def main() -> None:
    parser = argparse.ArgumentParser(description="Create evidence-safe draft canon cards from split chapters.")
    parser.add_argument("manifest")
    parser.add_argument("chapters_dir")
    parser.add_argument("output_dir")
    args = parser.parse_args()
    cards = build_canon_cards(args.manifest, args.chapters_dir, args.output_dir)
    print(f"cards={len(cards)}")


if __name__ == "__main__":
    main()
