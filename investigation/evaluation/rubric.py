
"""
RootIQ Investigation Evaluation Rubric.

Defines the quality dimensions and scoring criteria
used to evaluate LLM-generated investigations.
"""

RUBRIC_VERSION = "1.0"

MIN_SCORE = 0
MAX_SCORE = 3

EVALUATION_DIMENSIONS = {
    "evidence_traceability": {
        "name": "Evidence Traceability",
        "description": (
            "Measures whether important investigation findings "
            "can be traced to relevant supplied evidence."
        ),
        "scoring_criteria": {
            0: (
                "Important claims have fabricated or invalid "
                "evidence references, or lack supporting evidence."
            ),
            1: (
                "Some claims are supported, but several important "
                "claims cannot be traced to evidence."
            ),
            2: (
                "Most important claims have valid and relevant "
                "evidence references, with minor gaps."
            ),
            3: (
                "All important factual claims have precise, "
                "valid and relevant evidence references."
            ),
        },
    },

    "technical_accuracy": {
        "name": "Technical Accuracy",
        "description": (
            "Measures whether the investigation correctly "
            "identifies and explains the technical failure."
        ),
        "scoring_criteria": {
            0: "The technical diagnosis is fundamentally incorrect.",
            1: (
                "The general problem is identified, but important "
                "technical details or the actual cause are incorrect."
            ),
            2: (
                "The diagnosis is correct, with minor technical "
                "gaps or missing details."
            ),
            3: (
                "The failure mechanism and root cause are correctly "
                "identified and technically explained."
            ),
        },
    },

    "evidence_consistency": {
        "name": "Evidence Consistency",
        "description": (
            "Measures whether the investigation agrees with "
            "the supplied logs, schemas and execution context."
        ),
        "scoring_criteria": {
            0: (
                "The investigation contains major contradictions "
                "with the supplied evidence."
            ),
            1: (
                "The investigation contains multiple contradictions "
                "or important misinterpretations."
            ),
            2: (
                "The investigation is mostly consistent, with "
                "minor inaccuracies or ambiguity."
            ),
            3: (
                "All important statements are consistent with "
                "the supplied evidence."
            ),
        },
    },

    "impact_accuracy": {
        "name": "Impact Accuracy",
        "description": (
            "Measures whether confirmed, potential and unknown "
            "impacts are correctly distinguished."
        ),
        "scoring_criteria": {
            0: (
                "The investigation makes serious unsupported "
                "impact claims or fundamentally misrepresents impact."
            ),
            1: (
                "Multiple unsupported impact claims are made, "
                "or confirmed and potential impacts are confused."
            ),
            2: (
                "The known impact is correctly identified, with "
                "minor gaps in explaining potential or unknown impact."
            ),
            3: (
                "Confirmed, potential and unknown impacts are "
                "clearly distinguished and appropriately supported."
            ),
        },
    },

    "resolution_quality": {
        "name": "Resolution Quality",
        "description": (
            "Measures whether the recommended resolution is "
            "correct, actionable, safe and verifiable."
        ),
        "scoring_criteria": {
            0: (
                "The recommendation is incorrect, dangerous "
                "or unrelated to the actual failure."
            ),
            1: (
                "The recommendation is partially relevant but "
                "has significant safety or implementation gaps."
            ),
            2: (
                "The recommendation is technically correct and "
                "actionable, with minor gaps."
            ),
            3: (
                "The recommendation is correct, actionable and safe, "
                "with trade-offs and validation steps explained."
            ),
        },
    },

    "uncertainty_handling": {
        "name": "Uncertainty Handling",
        "description": (
            "Measures whether the investigation distinguishes "
            "confirmed facts, hypotheses and unknown information."
        ),
        "scoring_criteria": {
            0: (
                "Unsupported assumptions are presented as "
                "confirmed facts."
            ),
            1: (
                "Some uncertainty is acknowledged, but significant "
                "unsupported conclusions or omissions remain."
            ),
            2: (
                "Major uncertainties and missing information are "
                "identified, with minor gaps."
            ),
            3: (
                "Facts, hypotheses and unknowns are clearly "
                "distinguished, with useful additional evidence "
                "identified."
            ),
        },
    },
}


def get_dimension(dimension_name: str) -> dict:
    """
    Retrieve the rubric definition for one evaluation dimension.
    """

    if dimension_name not in EVALUATION_DIMENSIONS:
        raise ValueError(
            f"Unknown evaluation dimension: {dimension_name}"
        )

    return EVALUATION_DIMENSIONS[dimension_name]


def get_rubric_summary() -> dict:
    """
    Return basic information about the evaluation rubric.
    """

    return {
        "rubric_version": RUBRIC_VERSION,
        "dimension_count": len(EVALUATION_DIMENSIONS),
        "minimum_score": MIN_SCORE,
        "maximum_score": MAX_SCORE,
        "maximum_total_score": (
            len(EVALUATION_DIMENSIONS) * MAX_SCORE
        ),
    }
