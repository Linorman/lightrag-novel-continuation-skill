from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import dump_data, read_text, write_text
except ImportError:  # pragma: no cover - script execution path.
    from novel_tool_utils import dump_data, read_text, write_text


VOLUME_RE = re.compile(r"^\s*(第[一二三四五六七八九十百千万零〇两\d]+[卷部集]|Volume\s+\d+|Book\s+\d+)\b", re.I)
CHAPTER_RE = re.compile(r"^\s*(第[一二三四五六七八九十百千万零〇两\d]+[章节话]|Chapter\s+\d+|Episode\s+\d+)\b", re.I)
SIDE_RE = re.compile(r"(番外|外传|特典|Side\s+Story|Extra|Special)", re.I)
PROLOGUE_RE = re.compile(r"(序章|楔子|Prologue)", re.I)
EPILOGUE_RE = re.compile(r"(终章|尾声|Epilogue)", re.I)


def split_novel_file(source_text: str | Path, output_dir: str | Path, *, novel_id: str) -> dict[str, Any]:
    source_path = Path(source_text)
    out_dir = Path(output_dir)
    lines = read_text(source_path).splitlines()
    chapters = _detect_chapters(lines)

    if not chapters and lines:
        chapters = [
            {
                "chapter_id": "v01_c001",
                "volume_id": "v01",
                "title": source_path.stem,
                "line_start": 1,
                "line_end": len(lines),
                "chapter_type": "main",
                "pov": None,
                "major_characters": [],
            }
        ]

    for index, chapter in enumerate(chapters):
        chapter["previous_chapter_id"] = chapters[index - 1]["chapter_id"] if index else None
        chapter["next_chapter_id"] = chapters[index + 1]["chapter_id"] if index + 1 < len(chapters) else None
        _write_chapter(out_dir, chapter, lines)

    manifest = {
        "novel_id": novel_id,
        "source_text": str(source_path),
        "chapters": chapters,
    }
    dump_data(manifest, out_dir / "manifest.yaml")
    return manifest


def _detect_chapters(lines: list[str]) -> list[dict[str, Any]]:
    chapters: list[dict[str, Any]] = []
    current_volume = "v01"
    volume_index = 0
    main_counts: dict[str, int] = {}
    side_counts: dict[str, int] = {}
    active: dict[str, Any] | None = None

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue

        if VOLUME_RE.search(stripped) and not CHAPTER_RE.search(stripped) and not SIDE_RE.search(stripped):
            volume_index += 1
            current_volume = f"v{volume_index:02d}"
            main_counts.setdefault(current_volume, 0)
            side_counts.setdefault(current_volume, 0)
            continue

        if not _is_chapter_heading(stripped):
            continue

        if active is not None:
            active["line_end"] = line_number - 1
            chapters.append(active)

        chapter_type = _chapter_type(stripped)
        if chapter_type == "side_story":
            side_counts[current_volume] = side_counts.get(current_volume, 0) + 1
            chapter_id = f"{current_volume}_s{side_counts[current_volume]:03d}"
        else:
            main_counts[current_volume] = main_counts.get(current_volume, 0) + 1
            chapter_id = f"{current_volume}_c{main_counts[current_volume]:03d}"

        active = {
            "chapter_id": chapter_id,
            "volume_id": current_volume,
            "title": stripped,
            "line_start": line_number,
            "line_end": line_number,
            "chapter_type": chapter_type,
            "pov": None,
            "major_characters": [],
        }

    if active is not None:
        active["line_end"] = len(lines)
        chapters.append(active)

    return chapters


def _is_chapter_heading(line: str) -> bool:
    return bool(CHAPTER_RE.search(line) or SIDE_RE.search(line) or PROLOGUE_RE.search(line) or EPILOGUE_RE.search(line))


def _chapter_type(line: str) -> str:
    if SIDE_RE.search(line):
        return "side_story"
    if PROLOGUE_RE.search(line):
        return "prologue"
    if EPILOGUE_RE.search(line):
        return "epilogue"
    return "main"


def _write_chapter(out_dir: Path, chapter: dict[str, Any], lines: list[str]) -> None:
    selected = lines[chapter["line_start"] - 1 : chapter["line_end"]]
    write_text(out_dir / "chapters" / f"{chapter['chapter_id']}.md", "\n".join(selected).rstrip() + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Split cleaned novel text into chapter files and manifest.yaml.")
    parser.add_argument("source_text")
    parser.add_argument("output_dir")
    parser.add_argument("--novel-id", required=True)
    args = parser.parse_args()
    manifest = split_novel_file(args.source_text, args.output_dir, novel_id=args.novel_id)
    print(Path(args.output_dir) / "manifest.yaml")
    print(f"chapters={len(manifest['chapters'])}")


if __name__ == "__main__":
    main()
