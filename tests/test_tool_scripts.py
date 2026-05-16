from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_draft_claims import audit_claims  # noqa: E402
from scripts.audit_style import audit_style  # noqa: E402
from scripts.build_canon_cards import build_canon_cards  # noqa: E402
from scripts.build_context_capsule import build_context_capsule  # noqa: E402
from scripts.build_style_profiles import build_style_profile  # noqa: E402
from scripts.merge_scenes import merge_scene_files  # noqa: E402
from scripts.novel_tool_utils import load_data  # noqa: E402
from scripts.retrieve_context_pack import build_context_pack  # noqa: E402
from scripts.split_novel import split_novel_file  # noqa: E402


REQUIRED_TOOL_SCRIPTS = [
    "split_novel.py",
    "build_canon_cards.py",
    "build_context_capsule.py",
    "build_style_profiles.py",
    "retrieve_context_pack.py",
    "audit_draft_claims.py",
    "audit_style.py",
    "merge_scenes.py",
]


def test_required_tool_scripts_exist_in_root_and_language_packages():
    for script_name in REQUIRED_TOOL_SCRIPTS:
        assert (ROOT / "scripts" / script_name).is_file()
        assert (ROOT / "skills" / "en-US" / "scripts" / script_name).is_file()
        assert (ROOT / "skills" / "zh-CN" / "scripts" / script_name).is_file()


def test_split_novel_writes_manifest_and_chapter_files(tmp_path):
    source = tmp_path / "novel.txt"
    source.write_text(
        "\n".join(
            [
                "第一卷 幼年期",
                "第一话「开始」",
                "林照推开门。",
                "他听见灰塔深处有水声。",
                "第二话「继续」",
                "沈珩没有出现。",
                "只剩一枚旧扣子。",
            ]
        ),
        encoding="utf-8",
    )

    manifest = split_novel_file(source, tmp_path / "out", novel_id="demo")

    assert manifest["novel_id"] == "demo"
    assert [chapter["chapter_id"] for chapter in manifest["chapters"]] == ["v01_c001", "v01_c002"]
    assert manifest["chapters"][0]["line_start"] == 2
    assert manifest["chapters"][0]["line_end"] == 4
    assert (tmp_path / "out" / "chapters" / "v01_c001.md").read_text(encoding="utf-8").startswith(
        "第一话"
    )
    loaded = load_data(tmp_path / "out" / "manifest.yaml")
    assert loaded["chapters"][1]["previous_chapter_id"] == "v01_c001"


def test_build_canon_cards_creates_evidence_safe_drafts(tmp_path):
    manifest = split_novel_file(_write_sample_novel(tmp_path), tmp_path / "split", novel_id="demo")

    cards = build_canon_cards(
        tmp_path / "split" / "manifest.yaml",
        tmp_path / "split" / "chapters",
        tmp_path / "cards",
    )

    assert len(cards) == 2
    first = cards[0]["canon_card"]
    assert first["chapter_id"] == manifest["chapters"][0]["chapter_id"]
    assert first["canon_status"] == "draft"
    assert first["character_states"] == {}
    assert first["source_refs"] == ["chapter:v01_c001:lines:2-4"]
    assert first["uncertain_facts"][0]["needs_user_or_canon_check"] is True
    assert (tmp_path / "cards" / "v01_c001.yaml").is_file()


def test_build_context_capsule_compacts_confirmed_stable_canon(tmp_path):
    card = {
        "canon_card": {
            "chapter_id": "v01_c001",
            "summary": "林照进入灰塔密道寻找沈珩。",
            "timeline_position": "After v01_c000; before v01_c002.",
            "character_states": {
                "林照": {
                    "goals": ["寻找沈珩"],
                    "knows": ["沈珩失踪"],
                    "does_not_know": ["沈珩被带去何处"],
                }
            },
            "active_threads": [{"thread_id": "t_missing", "description": "沈珩失踪。"}],
            "world_rules": [{"rule": "灰塔密道不能直通外城。"}],
            "forbidden_reveals": ["沈珩不能正面出现。"],
            "source_refs": ["chapter:v01_c001:lines:1-4"],
            "canon_status": "confirmed",
        }
    }
    card_path = tmp_path / "cards" / "v01_c001.yaml"
    card_path.parent.mkdir()
    card_path.write_text(__import__("json").dumps(card, ensure_ascii=False), encoding="utf-8")

    capsule = build_context_capsule(
        tmp_path / "cards",
        tmp_path / "canon_capsule.yaml",
        capsule_id="demo:global:v1",
        max_items_per_section=3,
    )["canon_capsule"]

    assert capsule["status"] == "ready"
    assert capsule["capsule_id"] == "demo:global:v1"
    assert capsule["major_characters"][0]["name"] == "林照"
    assert "灰塔密道不能直通外城。" in capsule["worldview"]
    assert "沈珩不能正面出现。" in capsule["standing_forbidden"]
    assert capsule["compression_policy"]["max_items_per_section"] == 3


def test_build_style_profile_generates_scene_type_profile(tmp_path):
    split_novel_file(_write_sample_novel(tmp_path), tmp_path / "split", novel_id="demo")

    profile = build_style_profile(
        tmp_path / "split" / "manifest.yaml",
        tmp_path / "split" / "chapters",
        tmp_path / "style.yaml",
        scene_type="daily_dialogue",
    )

    style_profile = profile["style_profile"]
    assert style_profile["status"] == "ready"
    assert style_profile["scope"]["scene_type"] == "daily_dialogue"
    assert style_profile["dialogue"]["dialogue_ratio"] != "unknown"
    assert style_profile["source_refs"] == [
        "chapter:v01_c001:lines:2-4",
        "chapter:v01_c002:lines:5-7",
    ]


def test_build_style_profile_extracts_recurring_terms_and_imagery(tmp_path):
    source = tmp_path / "novel.txt"
    source.write_text(
        "\n".join(
            [
                "第一话「灰塔」",
                "灰塔里有水声。",
                "灰塔深处仍是水声。",
                "「别出声。」林照说。",
                "「别出声。」他又说。",
            ]
        ),
        encoding="utf-8",
    )
    split_novel_file(source, tmp_path / "split", novel_id="demo")

    profile = build_style_profile(
        tmp_path / "split" / "manifest.yaml",
        tmp_path / "split" / "chapters",
        tmp_path / "style.yaml",
        scene_type="suspense",
    )["style_profile"]

    assert "灰塔" in profile["diction"]["recurring_phrases"]
    assert "水声" in profile["imagery"]["common_imagery"]
    assert "别出声" in profile["dialogue"]["speaker_habits"]


def test_retrieve_context_pack_merges_manifest_cards_profile_and_retrieval_results():
    manifest = {
        "novel_id": "demo",
        "source_text": "novel.txt",
        "chapters": [{"chapter_id": "v01_c001", "line_start": 1, "line_end": 3}],
    }
    canon_card = {
        "canon_card": {
            "chapter_id": "v01_c001",
            "summary": "Lin Zhao enters the Gray Tower tunnel.",
            "entry_state": "Before the tunnel.",
            "exit_state": "Inside the tunnel.",
            "timeline_position": "After chapter one.",
            "character_states": {"Lin Zhao": {"knows": ["Shen Heng is missing"], "does_not_know": []}},
            "active_threads": [],
            "world_rules": [],
            "forbidden_reveals": ["Shen Heng must not appear directly."],
            "source_refs": ["chapter:v01_c001:lines:1-3"],
            "canon_status": "confirmed",
        }
    }
    style_profile = {
        "style_profile": {
            "profile_id": "style:demo",
            "status": "ready",
            "scope": {"source_chapters": ["v01_c001"], "scene_type": "daily_dialogue"},
            "source_refs": ["chapter:v01_c001:lines:1-3"],
        }
    }
    retrieval_results = [
        {
            "query_id": "R01_adjacent_plot",
            "mode": "mix",
            "query": "state",
            "chunks": [{"source_ref": "R01:chunk:1", "text": "Lin Zhao enters the tunnel."}],
            "entities": [{"name": "Lin Zhao"}],
            "relationships": [],
            "references": [{"file_path": "v01_c001.md"}],
            "metadata": {"only_context": True},
        }
    ]
    canon_capsule = {
        "canon_capsule": {
            "capsule_id": "demo:global:v1",
            "status": "ready",
            "scope": {"source": "confirmed canon cards"},
            "story_so_far": ["Lin Zhao enters the Gray Tower tunnel."],
            "worldview": [],
            "major_characters": [],
            "standing_forbidden": ["Shen Heng must not appear directly."],
            "open_threads": [],
            "style_reminders": [],
            "source_refs": ["chapter:v01_c001:lines:1-3"],
            "compression_policy": {"max_items_per_section": 8, "max_chars_per_item": 80},
        }
    }

    pack = build_context_pack(
        brief={"brief": {"target": "S01"}},
        manifest=manifest,
        canon_cards=[canon_card],
        style_profile=style_profile,
        retrieval_results=retrieval_results,
        canon_capsule=canon_capsule,
    )

    context_pack = pack["canon_context_pack"]
    assert context_pack["readiness"]["status"] == "ready"
    assert context_pack["scene_contract_readiness"]["status"] == "ready"
    assert context_pack["chapter_manifest"]["novel_id"] == "demo"
    assert context_pack["canon_cards"][0]["chapter_id"] == "v01_c001"
    assert context_pack["canon_capsule"]["capsule_id"] == "demo:global:v1"
    assert context_pack["source_index"][0]["source_ref"] == "R01:chunk:1"


def test_audit_draft_claims_flags_unsupported_high_risk_fact():
    context_pack = {
        "canon_context_pack": {
            "evidence_ledger": {
                "A_confirmed": [{"claim": "Lin Zhao enters the Gray Tower tunnel.", "source_refs": ["c1"]}],
                "B_inferred": [],
                "D_forbidden": [{"forbidden_item": "Shen Heng must not die.", "reason": "No evidence."}],
            }
        }
    }
    scene_contract = {
        "scene_contract": {
            "scene_id": "S01",
            "creative_budget": {
                "low_risk_allowed": ["footsteps"],
                "requires_evidence": ["death", "ability breakthrough"],
                "forbidden_without_approval": ["death", "ability breakthrough"],
            },
        }
    }

    audit = audit_claims(
        "Lin Zhao enters the Gray Tower tunnel. Shen Heng dies and Lin Zhao unlocks forbidden magic.",
        context_pack,
        scene_contract,
    )

    assert audit["claim_audit"]["status"] == "needs_revision"
    issue_types = {issue["type"] for issue in audit["claim_audit"]["issues"]}
    assert "high_risk_without_evidence" in issue_types


def test_audit_draft_claims_flags_unapproved_named_entity_intro():
    context_pack = {
        "canon_context_pack": {
            "evidence_ledger": {
                "A_confirmed": [{"claim": "林照独自进入灰塔。", "source_refs": ["c1"]}],
                "B_inferred": [],
                "D_forbidden": [],
            },
            "character_states": {"林照": {"knows": [], "does_not_know": []}},
        }
    }
    scene_contract = {
        "scene_contract": {
            "scene_id": "S01",
            "allowed_information_gain": [],
            "evidence_dependencies": [],
            "creative_budget": {
                "low_risk_allowed": ["脚步声"],
                "requires_evidence": ["新人物"],
                "forbidden_without_approval": ["新人物"],
            },
        }
    }

    audit = audit_claims("林照停在门边，一个名叫白遥的人从暗处走出来。", context_pack, scene_contract)

    issue_types = {issue["type"] for issue in audit["claim_audit"]["issues"]}
    assert "new_named_entity_without_evidence" in issue_types


def test_audit_style_flags_taboo_genre_voice_without_fact_rewrite():
    style_profile = {
        "style_profile": {
            "profile_id": "style:demo",
            "status": "ready",
            "diction": {"taboo_phrases": ["destined king"]},
            "taboo_style_moves": ["modern power fantasy declaration"],
            "source_refs": ["style:sample"],
        }
    }

    audit = audit_style(
        "Lin Zhao knew he was the destined king, born to dominate the world.",
        style_profile,
        {"scene_contract": {"scene_id": "S01"}},
    )

    assert audit["style_audit"]["status"] == "needs_revision"
    assert audit["style_audit"]["deviations"][0]["type"] in {"diction", "genre_voice"}
    assert "不改变事实" in audit["style_audit"]["deviations"][0]["fix_strategy"] or "preserve" in audit[
        "style_audit"
    ]["deviations"][0]["fix_strategy"]


def test_audit_style_flags_modelisms_and_repeated_sentence_moves():
    style_profile = {
        "style_profile": {
            "profile_id": "style:demo",
            "status": "ready",
            "diction": {"taboo_phrases": []},
            "taboo_style_moves": [],
            "source_refs": ["style:sample"],
        }
    }

    audit = audit_style(
        "仿佛有什么东西沉了下去。仿佛这一切从未发生。不是恐惧，而是某种更深的东西。",
        style_profile,
        {"scene_contract": {"scene_id": "S01"}},
    )

    style_audit = audit["style_audit"]
    deviation_types = {item["type"] for item in style_audit["deviations"]}
    assert "modelism" in deviation_types
    assert style_audit["modelism_count"] >= 2


def test_merge_scenes_outputs_single_article_in_scene_order(tmp_path):
    scene_two = tmp_path / "scene_S02_final.md"
    scene_one = tmp_path / "scene_S01_final.md"
    scene_one.write_text("林照推开门。\n\n他停住脚步。\n", encoding="utf-8")
    scene_two.write_text("# S02\n\n灰塔深处传来水声。\n", encoding="utf-8")

    result = merge_scene_files(
        [scene_two, scene_one],
        tmp_path / "chapter_merged.md",
        title="第48章",
        include_scene_headings=True,
    )

    merged = (tmp_path / "chapter_merged.md").read_text(encoding="utf-8")
    assert result["scene_count"] == 2
    assert result["output_path"].endswith("chapter_merged.md")
    assert merged.index("林照推开门") < merged.index("灰塔深处")
    assert merged.startswith("# 第48章")
    assert "## S01" in merged
    assert "## S02" in merged


def _write_sample_novel(tmp_path: Path) -> Path:
    source = tmp_path / "novel.txt"
    source.write_text(
        "\n".join(
            [
                "第一卷 幼年期",
                "第一话「开始」",
                "林照推开门。",
                "「你听见了吗？」他问。",
                "第二话「继续」",
                "沈珩没有出现。",
                "灰塔的水声一下一下敲在墙里。",
            ]
        ),
        encoding="utf-8",
    )
    return source
