from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import write_text
except ImportError:  # pragma: no cover - script execution path.
    from novel_tool_utils import write_text


SCENE_ID_RE = re.compile(r"(?:^|[_\-\s])(S\d{1,4}|scene[_\-\s]?\d{1,4})(?:[_\-\s.]|$)", re.I)


def merge_scene_files(
    scene_paths: list[str | Path],
    output_path: str | Path,
    *,
    title: str | None = None,
    include_scene_headings: bool = False,
    separator: str = "\n\n",
) -> dict[str, Any]:
    """Merge final per-scene prose files into one article/chapter manuscript."""
    sorted_paths = sorted([Path(path) for path in scene_paths], key=_scene_sort_key)
    sections: list[str] = []

    if title:
        sections.append(f"# {title.strip()}")

    for index, path in enumerate(sorted_paths, start=1):
        text = _clean_scene_text(path.read_text(encoding="utf-8"))
        if include_scene_headings:
            sections.append(f"## {_scene_label(path, index)}")
        sections.append(text)

    merged = separator.join(section.strip() for section in sections if section.strip()).strip() + "\n"
    write_text(output_path, merged)
    return {
        "output_path": str(output_path),
        "scene_count": len(sorted_paths),
        "scenes": [str(path) for path in sorted_paths],
    }


def merge_scene_dir(
    scene_dir: str | Path,
    output_path: str | Path,
    *,
    pattern: str = "scene_*_final.md",
    title: str | None = None,
    include_scene_headings: bool = False,
) -> dict[str, Any]:
    paths = sorted(Path(scene_dir).glob(pattern), key=_scene_sort_key)
    if not paths:
        raise ValueError(f"No scene files matched {pattern!r} in {scene_dir}.")
    return merge_scene_files(
        paths,
        output_path,
        title=title,
        include_scene_headings=include_scene_headings,
    )


def _clean_scene_text(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("---"):
        parts = stripped.split("---", 2)
        if len(parts) == 3:
            stripped = parts[2].strip()
    return stripped


def _scene_sort_key(path: Path) -> tuple[int, str]:
    label = _scene_label(path, 9999)
    match = re.search(r"\d+", label)
    number = int(match.group(0)) if match else 9999
    return (number, path.name.lower())


def _scene_label(path: Path, fallback_index: int) -> str:
    match = SCENE_ID_RE.search(path.name)
    if match:
        raw = match.group(1).upper().replace("SCENE", "S").replace("_", "").replace("-", "").replace(" ", "")
        number = re.search(r"\d+", raw)
        if number:
            return f"S{int(number.group(0)):02d}"
    return f"S{fallback_index:02d}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge final per-scene prose files into one article/chapter manuscript.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--scene-dir", help="Directory containing scene files.")
    source.add_argument("--scene", action="append", dest="scenes", help="Scene file path. Repeat for multiple scenes.")
    parser.add_argument("--pattern", default="scene_*_final.md", help="Glob pattern used with --scene-dir.")
    parser.add_argument("--output", required=True)
    parser.add_argument("--title")
    parser.add_argument("--include-scene-headings", action="store_true")
    args = parser.parse_args()

    if args.scene_dir:
        result = merge_scene_dir(
            args.scene_dir,
            args.output,
            pattern=args.pattern,
            title=args.title,
            include_scene_headings=args.include_scene_headings,
        )
    else:
        result = merge_scene_files(
            args.scenes,
            args.output,
            title=args.title,
            include_scene_headings=args.include_scene_headings,
        )

    print(result["output_path"])
    print(f"scenes={result['scene_count']}")


if __name__ == "__main__":
    main()
