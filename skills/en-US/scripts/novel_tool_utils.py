from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def load_data(path: str | Path) -> Any:
    """Load JSON or YAML-like data. JSON is emitted by these tools and is valid YAML."""
    text = Path(path).read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml
        except ImportError as exc:  # pragma: no cover - depends on environment.
            raise ValueError(f"{path} is not JSON and PyYAML is not installed.") from exc
        return yaml.safe_load(text)


def dump_data(data: Any, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_text(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_text(path: str | Path, text: str) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def line_source_ref(chapter: dict[str, Any]) -> str:
    return f"chapter:{chapter['chapter_id']}:lines:{chapter['line_start']}-{chapter['line_end']}"


def unwrap_named_artifact(value: Any, key: str) -> Any:
    if isinstance(value, dict) and key in value:
        return value[key]
    return value


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？!?\.])\s+|(?<=[。！？!?\.])", text)
    return [part.strip() for part in parts if part.strip()]


def nonempty_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def short_excerpt(text: str, limit: int = 90) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    if len(compact) <= limit:
        return compact
    return compact[: limit - 1].rstrip() + "..."


def add_common_io_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--pretty", action="store_true", help="Print the generated artifact path or JSON.")
