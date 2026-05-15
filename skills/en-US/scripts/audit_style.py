from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import dump_data, load_data, read_text, unwrap_named_artifact
except ImportError:  # pragma: no cover
    from novel_tool_utils import dump_data, load_data, read_text, unwrap_named_artifact


GENRE_VOICE_PATTERNS = [
    r"destined to dominate",
    r"born to dominate",
    r"ultimate power",
    r"fate itself",
    r"龙傲天",
    r"天命之子",
    r"震惊全场",
    r"王霸之气",
]


def audit_style(scene_draft: str, style_profile: dict[str, Any], scene_contract: dict[str, Any] | None = None) -> dict[str, Any]:
    profile = unwrap_named_artifact(style_profile, "style_profile")
    contract = unwrap_named_artifact(scene_contract or {}, "scene_contract")
    scene_id = contract.get("scene_id", "S01")
    deviations = []

    if profile.get("status") == "blocked":
        return {
            "style_audit": {
                "status": "blocked",
                "scene_id": scene_id,
                "profile_refs": [profile.get("profile_id")],
                "matched": [],
                "deviations": [
                    {
                        "severity": "high",
                        "type": "genre_voice",
                        "quote": "",
                        "expected": "A usable Style Profile.",
                        "actual": "Style Profile is blocked.",
                        "fix_strategy": "Build a Style Profile from adjacent or same-scene-type samples before style revision.",
                    }
                ],
                "rewrite_scope": "broad",
            }
        }

    taboo_phrases = list((profile.get("diction") or {}).get("taboo_phrases") or [])
    for phrase in taboo_phrases:
        if phrase and phrase.lower() in scene_draft.lower():
            deviations.append(
                {
                    "severity": "medium",
                    "type": "diction",
                    "quote": phrase,
                    "expected": "Avoid taboo phrases from the Style Profile.",
                    "actual": f"Draft uses taboo phrase: {phrase}",
                    "fix_strategy": "Replace the phrase while preserving the existing fact structure; 不改变事实，只修语气和措辞。",
                }
            )

    for pattern in GENRE_VOICE_PATTERNS:
        match = re.search(pattern, scene_draft, re.I)
        if match:
            deviations.append(
                {
                    "severity": "high",
                    "type": "genre_voice",
                    "quote": match.group(0),
                    "expected": "Stay within the source Style Profile's genre voice.",
                    "actual": "Draft introduces modern power-fantasy or summary-webnovel voice.",
                    "fix_strategy": "Local style rewrite only; preserve facts and avoid adding new claims. 不改变事实。",
                }
            )

    expected_pov = ((profile.get("voice") or {}).get("pov") or "").lower()
    if "first" in expected_pov and re.search(r"\b(he|she|his|her)\b", scene_draft, re.I):
        deviations.append(
            {
                "severity": "high",
                "type": "pov_drift",
                "quote": "third-person pronoun detected",
                "expected": "First-person narration from the Style Profile.",
                "actual": "Draft appears to use third-person narration.",
                "fix_strategy": "Restore first-person POV without changing scene facts.",
            }
        )

    status = "needs_revision" if deviations else "pass"
    return {
        "style_audit": {
            "status": status,
            "scene_id": scene_id,
            "profile_refs": [profile.get("profile_id")],
            "matched": [] if deviations else ["No deterministic style drift detected by audit_style.py."],
            "deviations": deviations,
            "rewrite_scope": "local" if deviations else "none",
        }
    }


def audit_style_from_files(*, draft_path: str | Path, style_profile_path: str | Path, scene_contract_path: str | Path, output_path: str | Path) -> dict[str, Any]:
    audit = audit_style(read_text(draft_path), load_data(style_profile_path), load_data(scene_contract_path))
    dump_data(audit, output_path)
    return audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit scene prose against a Style Profile.")
    parser.add_argument("--draft", required=True)
    parser.add_argument("--style-profile", required=True)
    parser.add_argument("--scene-contract", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    audit_style_from_files(
        draft_path=args.draft,
        style_profile_path=args.style_profile,
        scene_contract_path=args.scene_contract,
        output_path=args.output,
    )
    print(args.output)


if __name__ == "__main__":
    main()
