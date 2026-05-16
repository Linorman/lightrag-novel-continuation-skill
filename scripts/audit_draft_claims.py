from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

try:
    from .novel_tool_utils import dump_data, load_data, read_text, split_sentences, unwrap_named_artifact
except ImportError:  # pragma: no cover
    from novel_tool_utils import dump_data, load_data, read_text, split_sentences, unwrap_named_artifact


HIGH_RISK_PATTERNS = [
    r"\bdie[sd]?\b|\bdeath\b|\bkilled?\b|死亡|死去|杀死",
    r"\bbetray(?:s|ed)?\b|背叛",
    r"\bpregnan(?:t|cy)\b|怀孕",
    r"\bresurrect(?:s|ed)?\b|复活",
    r"\bunlock(?:s|ed)?\b.*\b(power|magic|ability)\b|能力突破|禁忌魔法|forbidden magic",
    r"final antagonist|幕后黑手|最终反派|主线谜底",
]


def audit_claims(scene_draft: str, context_pack: dict[str, Any], scene_contract: dict[str, Any]) -> dict[str, Any]:
    pack = unwrap_named_artifact(context_pack, "canon_context_pack")
    contract = unwrap_named_artifact(scene_contract, "scene_contract")
    confirmed = [item.get("claim", "") for item in (pack.get("evidence_ledger", {}).get("A_confirmed") or [])]
    forbidden = [item.get("forbidden_item", "") for item in (pack.get("evidence_ledger", {}).get("D_forbidden") or [])]
    known_terms = _known_terms(pack, contract, confirmed, forbidden)
    sentences = split_sentences(scene_draft)
    claims = []
    issues = []
    unsupported = []
    budget_violations = []

    for sentence in sentences:
        risk = _risk(sentence)
        support_status = _support_status(sentence, risk, confirmed, forbidden)
        claim = {
            "claim": sentence,
            "risk": risk,
            "support_status": support_status,
            "source_refs": [],
            "quote": sentence,
        }
        claims.append(claim)

        if risk == "high" and support_status in {"unsupported", "contradicted"}:
            unsupported.append(sentence)
            issue_type = "contradicted_claim" if support_status == "contradicted" else "high_risk_without_evidence"
            issues.append(
                {
                    "severity": "high",
                    "type": issue_type,
                    "quote": sentence,
                    "problem": "High-risk canon claim is not supported by the evidence ledger or Scene Contract.",
                    "fix_strategy": "Remove, soften to ambiguity, or replace with [NEEDS_CANON: ...] before prose delivery.",
                    "source_refs": [],
                }
            )

        if _violates_budget(sentence, contract):
            budget_violations.append(sentence)
            issues.append(
                {
                    "severity": "medium" if risk != "high" else "high",
                    "type": "creative_budget_violation",
                    "quote": sentence,
                    "problem": "The draft uses a requires-evidence or forbidden creative-budget item.",
                    "fix_strategy": "Move the claim back into the Scene Contract or remove it from the draft.",
                    "source_refs": [],
                }
            )

        for entity in _introduced_named_entities(sentence):
            if _is_known_term(entity, known_terms) or _contract_allows_new_entities(contract):
                continue
            unsupported.append(sentence)
            issues.append(
                {
                    "severity": "high",
                    "type": "new_named_entity_without_evidence",
                    "quote": sentence,
                    "problem": f"Draft introduces named entity '{entity}' without evidence or explicit Scene Contract allowance.",
                    "fix_strategy": "Remove the named entity, replace it with an unnamed low-risk detail, or add evidence and contract approval before drafting.",
                    "source_refs": [],
                }
            )

    status = "needs_revision" if issues else "pass"
    return {
        "claim_audit": {
            "status": status,
            "scene_id": contract.get("scene_id", "S01"),
            "claims": claims,
            "unsupported_claims": unsupported,
            "overconfident_inferences": [],
            "creative_budget_violations": budget_violations,
            "issues": issues,
            "revision_scope": "local" if issues else "none",
        }
    }


def _risk(sentence: str) -> str:
    if any(re.search(pattern, sentence, re.I) for pattern in HIGH_RISK_PATTERNS):
        return "high"
    if len(sentence) > 120:
        return "medium"
    return "low"


def _support_status(sentence: str, risk: str, confirmed: list[str], forbidden: list[str]) -> str:
    lowered = sentence.lower()
    if any(item and _word_overlap(lowered, item.lower()) >= 0.45 for item in forbidden):
        return "contradicted"
    if risk == "high":
        return "supported" if any(_has_same_high_risk_claim(lowered, item.lower()) for item in confirmed) else "unsupported"
    return "supported" if any(_word_overlap(lowered, item.lower()) >= 0.5 for item in confirmed) else "contract_allowed"


def _has_same_high_risk_claim(sentence: str, confirmed: str) -> bool:
    return any(re.search(pattern, sentence, re.I) and re.search(pattern, confirmed, re.I) for pattern in HIGH_RISK_PATTERNS)


def _word_overlap(left: str, right: str) -> float:
    left_words = set(re.findall(r"[\w\u4e00-\u9fff]+", left.lower()))
    right_words = set(re.findall(r"[\w\u4e00-\u9fff]+", right.lower()))
    if not left_words or not right_words:
        return 0.0
    return len(left_words & right_words) / max(len(left_words), len(right_words))


def _violates_budget(sentence: str, contract: dict[str, Any]) -> bool:
    budget = contract.get("creative_budget") or {}
    terms = list(budget.get("requires_evidence") or []) + list(budget.get("forbidden_without_approval") or [])
    lowered = sentence.lower()
    return any(term and str(term).lower() in lowered for term in terms)


def _introduced_named_entities(sentence: str) -> list[str]:
    entities = []
    for pattern in (
        r"(?:名叫|叫作|叫做|自称)([\u4e00-\u9fff]{2,4})",
        r"(?:named|called)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
    ):
        for match in re.finditer(pattern, sentence):
            entity = match.group(1).strip()
            if entity:
                entities.append(entity)
    return entities


def _known_terms(pack: dict[str, Any], contract: dict[str, Any], confirmed: list[str], forbidden: list[str]) -> set[str]:
    terms = set()
    terms.update(str(item) for item in confirmed if item)
    terms.update(str(item) for item in forbidden if item)
    terms.update(str(name) for name in (pack.get("character_states") or {}).keys())
    for field in ("allowed_information_gain", "continuity_constraints", "forbidden_moves"):
        for item in contract.get(field, []) or []:
            terms.add(str(item))
    for dependency in contract.get("evidence_dependencies", []) or []:
        terms.add(str(dependency.get("claim_needed", "")))
    return terms


def _contract_allows_new_entities(contract: dict[str, Any]) -> bool:
    searchable = " ".join(
        str(item)
        for field in ("allowed_information_gain", "continuity_constraints")
        for item in (contract.get(field, []) or [])
    ).lower()
    return any(term in searchable for term in ("新人物", "new character", "named entity", "new named entity"))


def _is_known_term(entity: str, known_terms: set[str]) -> bool:
    lowered = entity.lower()
    return any(lowered == term.lower() or lowered in term.lower() for term in known_terms)


def audit_claims_from_files(*, draft_path: str | Path, context_pack_path: str | Path, scene_contract_path: str | Path, output_path: str | Path) -> dict[str, Any]:
    audit = audit_claims(read_text(draft_path), load_data(context_pack_path), load_data(scene_contract_path))
    dump_data(audit, output_path)
    return audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit factual claims in a scene draft against context and contract.")
    parser.add_argument("--draft", required=True)
    parser.add_argument("--context-pack", required=True)
    parser.add_argument("--scene-contract", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    audit_claims_from_files(
        draft_path=args.draft,
        context_pack_path=args.context_pack,
        scene_contract_path=args.scene_contract,
        output_path=args.output,
    )
    print(args.output)


if __name__ == "__main__":
    main()
