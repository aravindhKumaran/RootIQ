
"""
RootIQ Investigation Evaluation Result.

Combines numerical evaluation scores and
detected quality issues into one result.
"""

from investigation.evaluation.scorer import calculate_score
from investigation.evaluation.issue_catalog import (
    get_issue_definition,
    ISSUE_CATALOG_VERSION,
)
from investigation.evaluation.rubric import RUBRIC_VERSION


def build_evaluation_result(
    dimension_scores: dict,
    issue_codes: list[str] | None = None,
) -> dict:
    """
    Build a complete evaluation result.

    Scores and detected issues remain independent.
    A critical issue does not automatically modify
    the numerical score.
    """

    issue_codes = issue_codes or []

    # Calculate numerical quality score.
    scoring_result = calculate_score(dimension_scores)

    # Validate and retrieve detected issue definitions.
    detected_issues = []

    for issue_code in issue_codes:

        issue_definition = get_issue_definition(issue_code)

        detected_issues.append({
            "code": issue_code,
            "name": issue_definition["name"],
            "dimension": issue_definition["dimension"],
            "severity": issue_definition["severity"],
            "description": issue_definition["description"],
        })

    # Identify whether any critical issue exists.
    has_critical_issues = any(
        issue["severity"] == "critical"
        for issue in detected_issues
    )

    return {
        "rubric_version": RUBRIC_VERSION,
        "issue_catalog_version": ISSUE_CATALOG_VERSION,
        "dimension_scores": scoring_result["dimension_scores"],
        "total_score": scoring_result["total_score"],
        "maximum_score": scoring_result["maximum_score"],
        "percentage": scoring_result["percentage"],
        "detected_issues": detected_issues,
        "has_critical_issues": has_critical_issues,
        "evaluation_status": (
            "requires_review"
            if has_critical_issues
            else "completed"
        ),
    }
