from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

PROMPT_SEQUENCE = [
    "00_context_capsule_builder.md",
    "01_brief_parser.md",
    "02_retrieval_planner.md",
    "03_context_pack_builder.md",
    "04_style_profile_builder.md",
    "05_story_blueprint_writer.md",
    "05_scene_contract_writer.md",
    "06_contract_auditor.md",
    "07_scene_writer.md",
    "08_claim_auditor.md",
    "09_continuity_auditor.md",
    "10_style_auditor.md",
    "11_revision.md",
    "12_delta_extractor.md",
]

SCHEMA_FILES = [
    "manifest.schema.yaml",
    "context_capsule.schema.yaml",
    "canon_card.schema.yaml",
    "style_profile.schema.yaml",
    "scene_contract.schema.yaml",
    "claim_audit.schema.yaml",
    "continuity_audit.schema.yaml",
    "style_audit.schema.yaml",
    "story_blueprint.schema.yaml",
]

TOOL_SCRIPTS = [
    "split_novel.py",
    "build_canon_cards.py",
    "build_context_capsule.py",
    "build_style_profiles.py",
    "retrieve_context_pack.py",
    "audit_draft_claims.py",
    "audit_style.py",
    "merge_scenes.py",
]


def test_locale_skills_expose_quality_gate_prompt_sequence():
    for locale in ("en-US", "zh-CN"):
        skill_text = (ROOT / "skills" / locale / "SKILL.md").read_text(encoding="utf-8")
        prompt_dir = ROOT / "skills" / locale / "prompts"

        for prompt_file in PROMPT_SEQUENCE:
            assert (prompt_dir / prompt_file).is_file()
            assert f"prompts/{prompt_file}" in skill_text


def test_root_skills_reference_quality_gate_prompt_sequence():
    root_skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    zh_root_skill_text = (ROOT / "SKILL.zh-CN.md").read_text(encoding="utf-8")

    for prompt_file in PROMPT_SEQUENCE:
        assert f"skills/en-US/prompts/{prompt_file}" in root_skill_text
        assert f"skills/zh-CN/prompts/{prompt_file}" in zh_root_skill_text


def test_structural_quality_schemas_exist_for_both_locales():
    for locale in ("en-US", "zh-CN"):
        schema_dir = ROOT / "skills" / locale / "schemas"

        for schema_file in SCHEMA_FILES:
            assert (schema_dir / schema_file).is_file()


def test_context_pack_schema_requires_manifest_cards_profile_and_scene_contract_inputs():
    for locale in ("en-US", "zh-CN"):
        schema_text = (ROOT / "skills" / locale / "schemas" / "context_pack.schema.yaml").read_text(
            encoding="utf-8"
        )

        for key in (
            "chapter_manifest",
            "canon_cards",
            "canon_capsule",
            "style_profile",
            "scene_contract_readiness",
        ):
            assert key in schema_text


def test_story_blueprint_is_integrated_between_context_pack_and_scene_contract():
    for locale in ("en-US", "zh-CN"):
        skill_text = (ROOT / "skills" / locale / "SKILL.md").read_text(encoding="utf-8")
        blueprint_prompt = ROOT / "skills" / locale / "prompts" / "05_story_blueprint_writer.md"
        blueprint_schema = ROOT / "skills" / locale / "schemas" / "story_blueprint.schema.yaml"

        assert blueprint_prompt.is_file()
        assert blueprint_schema.is_file()
        assert skill_text.index("prompts/05_story_blueprint_writer.md") < skill_text.index(
            "prompts/05_scene_contract_writer.md"
        )


def test_skill_docs_mention_required_tool_scripts():
    docs = [
        ROOT / "SKILL.md",
        ROOT / "SKILL.zh-CN.md",
        ROOT / "skills" / "en-US" / "SKILL.md",
        ROOT / "skills" / "zh-CN" / "SKILL.md",
        ROOT / "README.md",
        ROOT / "README.zh-CN.md",
    ]

    for doc in docs:
        text = doc.read_text(encoding="utf-8")
        for script_name in TOOL_SCRIPTS:
            assert script_name in text
