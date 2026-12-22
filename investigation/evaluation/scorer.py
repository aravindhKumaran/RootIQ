
"""
RootIQ Investigation Evaluation Scorer.

Validates dimension scores and calculates
the overall investigation quality score.
"""

from investigation.evaluation.rubric import (
    EVALUATION_DIMENSIONS,
    MIN_SCORE,
    MAX_SCORE,
)


def calculate_score(dimension_scores: dict) -> dict:
    """
    Validate six dimension scores and calculate
    the total score and percentage.
    """

    expected_dimensions = set(EVALUATION_DIMENSIONS.keys())
    supplied_dimensions = set(dimension_scores.keys())

    # Check whether all required dimensions are supplied.
    missing_dimensions = expected_dimensions - supplied_dimensions

    if missing_dimensions:
        raise ValueError(
            f"Missing evaluation dimensions: {sorted(missing_dimensions)}"
        )

    # Check whether unexpected dimensions are supplied.
    unexpected_dimensions = supplied_dimensions - expected_dimensions

    if unexpected_dimensions:
        raise ValueError(
            f"Unknown evaluation dimensions: {sorted(unexpected_dimensions)}"
        )

    # Validate individual scores.
    for dimension, score in dimension_scores.items():

        if isinstance(score, bool) or not isinstance(score, int):
            raise ValueError(
                f"Score for '{dimension}' must be an integer."
            )

        if not MIN_SCORE <= score <= MAX_SCORE:
            raise ValueError(
                f"Score for '{dimension}' must be between "
                f"{MIN_SCORE} and {MAX_SCORE}."
            )

    total_score = sum(dimension_scores.values())

    maximum_total_score = (
        len(EVALUATION_DIMENSIONS) * MAX_SCORE
    )

    percentage = round(
        (total_score / maximum_total_score) * 100,
        2,
    )

    return {
        "dimension_scores": dimension_scores,
        "total_score": total_score,
        "maximum_score": maximum_total_score,
        "percentage": percentage,
    }
