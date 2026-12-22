
"""
RootIQ Investigation Evaluation Issue Catalog.

Defines identifiable investigation quality problems
that require attention independently of rubric scores.
"""

ISSUE_CATALOG_VERSION = "1.0"


CRITICAL_ISSUES = {
    "INVALID_EVIDENCE_REFERENCE": {
        "name": "Invalid Evidence Reference",
        "dimension": "evidence_traceability",
        "severity": "critical",
        "description": (
            "An investigation references evidence that does not exist "
            "or does not support the associated claim."
        ),
    },

    "UNSUPPORTED_IMPACT_CLAIM": {
        "name": "Unsupported Impact Claim",
        "dimension": "impact_accuracy",
        "severity": "critical",
        "description": (
            "An investigation presents unverified data loss, "
            "downstream failure or business impact as confirmed."
        ),
    },

    "CONTRADICTORY_ERROR_DETAILS": {
        "name": "Contradictory Error Details",
        "dimension": "evidence_consistency",
        "severity": "critical",
        "description": (
            "An investigation contains technical statements "
            "that contradict the supplied evidence."
        ),
    },

    "UNSUPPORTED_CODE_CHANGE": {
        "name": "Unsupported Code Change",
        "dimension": "resolution_quality",
        "severity": "critical",
        "description": (
            "A proposed code change is not justified by the "
            "available source code or investigation evidence."
        ),
    },

    "MISSING_VALIDATION_STEPS": {
        "name": "Missing Validation Steps",
        "dimension": "resolution_quality",
        "severity": "high",
        "description": (
            "A recommended resolution does not provide adequate "
            "steps to verify whether the proposed fix worked."
        ),
    },
}


def get_issue_definition(issue_code: str) -> dict:
    """
    Retrieve the definition of one evaluation issue.
    """

    if issue_code not in CRITICAL_ISSUES:
        raise ValueError(
            f"Unknown evaluation issue: {issue_code}"
        )

    return CRITICAL_ISSUES[issue_code]


def get_issue_catalog_summary() -> dict:
    """
    Return basic information about the issue catalog.
    """

    return {
        "catalog_version": ISSUE_CATALOG_VERSION,
        "issue_count": len(CRITICAL_ISSUES),
        "issue_codes": list(CRITICAL_ISSUES.keys()),
    }
