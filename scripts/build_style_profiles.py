from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import dump_data, line_source_ref, load_data, nonempty_lines, read_text, split_sentences
except ImportError:  # pragma: no cover
    from novel_tool_utils import dump_data, line_source_ref, load_data, nonempty_lines, read_text, split_sentences


DIALOGUE_RE = re.compile(r"^\s*(「|『|“|\")|」|』|”")
SENSORY_TERMS = {"sound", "smell", "cold", "warm", "dark", "light", "水声", "气味", "冰冷", "温热", "黑暗", "光"}
STOP_BIGRAMS = {
    "一个",
    "这个",
    "那个",
    "什么",
    "没有",
    "只是",
    "仍是",
    "又说",
}


def build_style_profile(
    manifest_path: str | Path,
    chapters_dir: str | Path,
    output_path: str | Path,
    *,
    scene_type: str = "mixed",
    source_chapter_ids: list[str] | None = None,
) -> dict[str, Any]:
    manifest = load_data(manifest_path)
    chapters = _select_chapters(manifest.get("chapters", []), source_chapter_ids)
    texts = [read_text(Path(chapters_dir) / f"{chapter['chapter_id']}.md") for chapter in chapters]
    combined = "\n\n".join(texts)
    lines = nonempty_lines(combined)
    sentences = split_sentences(combined)
    dialogue_lines = [line for line in lines if DIALOGUE_RE.search(line)]
    source_refs = [line_source_ref(chapter) for chapter in chapters]

    status = "ready" if sentences else "blocked"
    avg_sentence = _average([len(sentence) for sentence in sentences])
    avg_paragraph = _average([len(line) for line in lines])
    dialogue_ratio = "unknown" if not lines else f"{len(dialogue_lines)}/{len(lines)} lines ({round(len(dialogue_lines) / len(lines) * 100)}%)"

    profile = {
        "style_profile": {
            "profile_id": f"style:{manifest.get('novel_id', 'novel')}:{scene_type}:{_chapter_span(chapters)}",
            "status": status,
            "scope": {
                "source_chapters": [chapter["chapter_id"] for chapter in chapters],
                "scene_type": scene_type,
            },
            "voice": {
                "pov": _detect_pov(combined),
                "narration_distance": "close" if _contains_inner_markers(combined) else "neutral",
                "narrator_attitude": "derive from source refs; do not generalize beyond samples",
            },
            "rhythm": {
                "sentence_length_pattern": _length_pattern(avg_sentence),
                "paragraph_shape": _paragraph_shape(avg_paragraph),
                "pacing_pattern": "derived from adjacent sample order; preserve observation -> reaction -> action when present",
            },
            "diction": {
                "lexical_register": "plain/direct" if avg_sentence < 45 else "expository",
                "recurring_phrases": _frequent_terms(combined),
                "taboo_phrases": [],
                "modelism_watchlist": [
                    "仿佛",
                    "某种",
                    "像是",
                    "不是...而是...",
                    "as if",
                    "some kind of",
                ],
            },
            "dialogue": {
                "dialogue_ratio": dialogue_ratio,
                "speaker_habits": _dialogue_habits(combined),
                "attribution_style": "infer from source samples; avoid adding explanatory dialogue",
            },
            "imagery": {
                "sensory_density": _sensory_density(combined),
                "common_imagery": _common_imagery(combined),
                "forbidden_imagery": [],
            },
            "humor_and_emotion": {
                "humor_mode": "sample-dependent",
                "emotional_temperature": "restrained" if avg_sentence < 55 else "reflective",
            },
            "taboo_style_moves": [
                "summary-style webnovel narration",
                "modern power fantasy declaration",
                "ornate metaphor stack unsupported by samples",
            ],
            "source_refs": source_refs,
            "gaps": [] if status == "ready" else [{"gap": "No usable source text.", "impact": "high", "suggested_query": "Load adjacent chapters."}],
        }
    }
    dump_data(profile, output_path)
    return profile


def _select_chapters(chapters: list[dict[str, Any]], source_chapter_ids: list[str] | None) -> list[dict[str, Any]]:
    if not source_chapter_ids:
        return chapters
    wanted = set(source_chapter_ids)
    return [chapter for chapter in chapters if chapter.get("chapter_id") in wanted]


def _average(values: list[int]) -> float:
    return sum(values) / len(values) if values else 0.0


def _chapter_span(chapters: list[dict[str, Any]]) -> str:
    if not chapters:
        return "none"
    if len(chapters) == 1:
        return chapters[0]["chapter_id"]
    return f"{chapters[0]['chapter_id']}-{chapters[-1]['chapter_id']}"


def _detect_pov(text: str) -> str:
    if re.search(r"\bI\b|\bmy\b|我", text):
        return "first_person"
    return "unspecified"


def _contains_inner_markers(text: str) -> bool:
    return bool(re.search(r"\bthought\b|\bfelt\b|心想|觉得|意识到|明白", text, re.I))


def _length_pattern(avg_sentence: float) -> str:
    if avg_sentence <= 25:
        return "short sentences dominate"
    if avg_sentence <= 55:
        return "short-to-medium sentences with occasional longer reflection"
    return "medium-to-long explanatory sentences"


def _paragraph_shape(avg_paragraph: float) -> str:
    if avg_paragraph <= 45:
        return "short paragraphs"
    if avg_paragraph <= 110:
        return "medium paragraphs"
    return "long paragraphs"


def _sensory_density(text: str) -> str:
    lowered = text.lower()
    count = sum(lowered.count(term.lower()) for term in SENSORY_TERMS)
    if count == 0:
        return "low"
    if count <= 3:
        return "medium"
    return "high"


def _common_imagery(text: str) -> list[str]:
    lowered = text.lower()
    hits = []
    for term in sorted(SENSORY_TERMS, key=len, reverse=True):
        if term.lower() in lowered:
            hits.append(term)
    return hits[:10]


def _frequent_terms(text: str, *, limit: int = 12) -> list[str]:
    counts: dict[str, int] = {}

    for match in re.finditer(r"[\u4e00-\u9fff]{2,12}", text):
        segment = match.group(0)
        for size in (2, 3, 4):
            for index in range(0, max(len(segment) - size + 1, 0)):
                term = segment[index : index + size]
                if term in STOP_BIGRAMS:
                    continue
                counts[term] = counts.get(term, 0) + 1

    for match in re.finditer(r"\b[A-Za-z][A-Za-z'-]{2,}\b", text):
        term = match.group(0).lower()
        counts[term] = counts.get(term, 0) + 1

    ranked = sorted(
        ((term, count) for term, count in counts.items() if count >= 2),
        key=lambda item: (-item[1], -len(item[0]), item[0]),
    )
    return [term for term, _ in ranked[:limit]]


def _dialogue_habits(text: str, *, limit: int = 8) -> list[str]:
    counts: dict[str, int] = {}
    for quote in re.findall(r"[「『“\"]([^」』”\"]{1,30})[」』”\"]", text):
        cleaned = quote.strip(" ，。！？!?…")
        if not cleaned:
            continue
        counts[cleaned] = counts.get(cleaned, 0) + 1
    ranked = sorted(
        ((quote, count) for quote, count in counts.items() if count >= 2),
        key=lambda item: (-item[1], item[0]),
    )
    return [quote for quote, _ in ranked[:limit]]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a scene-type-specific style profile from chapter samples.")
    parser.add_argument("manifest")
    parser.add_argument("chapters_dir")
    parser.add_argument("output")
    parser.add_argument("--scene-type", default="mixed")
    parser.add_argument("--source-chapter", action="append", dest="source_chapters")
    args = parser.parse_args()
    build_style_profile(
        args.manifest,
        args.chapters_dir,
        args.output,
        scene_type=args.scene_type,
        source_chapter_ids=args.source_chapters,
    )
    print(args.output)


if __name__ == "__main__":
    main()
