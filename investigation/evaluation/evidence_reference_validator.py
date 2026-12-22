
"""
Validate evidence IDs and field paths in LLM-generated findings.
"""

import re
from typing import Any


EVIDENCE_REFERENCE_PATTERN = re.compile(
    r"\bevidence_id\s*[:#]?\s*(\d+)\s*-\s*"
    r"([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*)",
    re.IGNORECASE,
)


def field_path_exists(
    payload: dict[str, Any],
    field_path: str,
) -> bool:
    """
    Check whether a dot-separated field path exists
    in a nested evidence payload.
    """

    current = payload

    for field in field_path.split("."):

        if not isinstance(current, dict):
            return False

        if field not in current:
            return False

        current = current[field]

    return True


def validate_finding_evidence_references(
    findings: list[dict[str, Any]],
    available_evidence: dict[int, dict[str, Any]],
) -> dict[str, Any]:
    """
    Validate evidence IDs and their referenced payload fields.
    """

    invalid_references = []
    checked_references = 0

    for index, finding in enumerate(findings):

        reference = finding.get("evidence_reference", "")

        if not isinstance(reference, str):
            continue

        matches = EVIDENCE_REFERENCE_PATTERN.finditer(reference)

        for match in matches:

            evidence_id = int(match.group(1))
            field_path = match.group(2)

            checked_references += 1

            if evidence_id not in available_evidence:

                invalid_references.append({
                    "finding_index": index,
                    "evidence_reference": reference,
                    "referenced_evidence_id": evidence_id,
                    "referenced_field_path": field_path,
                    "reason": "evidence_id_not_found",
                })

                continue

            payload = available_evidence[evidence_id]

            if not field_path_exists(payload, field_path):

                invalid_references.append({
                    "finding_index": index,
                    "evidence_reference": reference,
                    "referenced_evidence_id": evidence_id,
                    "referenced_field_path": field_path,
                    "reason": "field_path_not_found",
                })

    return {
        "checked_references": checked_references,
        "invalid_references": invalid_references,
        "has_invalid_references": bool(invalid_references),
    }
