
"""
RootIQ Investigation Evaluation Prompt.

Evaluates the quality of an LLM-generated investigation
against the original evidence and RootIQ evaluation rubric.
"""

from investigation.evaluation.rubric import EVALUATION_DIMENSIONS
from investigation.evaluation.issue_catalog import CRITICAL_ISSUES


def get_evaluation_prompt() -> str:
    """
    Build the evaluation prompt using the canonical
    RootIQ rubric and issue catalog.
    """

    rubric_text = ""

    for dimension, definition in EVALUATION_DIMENSIONS.items():

        rubric_text += (
            f"\n\nDimension: {dimension}\n"
            f"Name: {definition['name']}\n"
            f"Description: {definition['description']}\n"
        )

        for score, criteria in definition["scoring_criteria"].items():
            rubric_text += f"Score {score}: {criteria}\n"

    issue_text = ""

    for code, definition in CRITICAL_ISSUES.items():

        issue_text += (
            f"\n\nIssue code: {code}\n"
            f"Name: {definition['name']}\n"
            f"Dimension: {definition['dimension']}\n"
            f"Severity: {definition['severity']}\n"
            f"Description: {definition['description']}\n"
        )

    return f"""
You are the RootIQ Investigation Quality Evaluator.

Your task is to evaluate an AI-generated investigation
against the original investigation evidence.

You must assess the quality and correctness of the investigation,
not merely its writing quality or apparent confidence.

EVALUATION RULES

1. Evaluate all six dimensions independently.
2. Assign an integer score from 0 to 3 for every dimension.
3. Follow the supplied scoring criteria strictly.
4. Judge factual claims against the original evidence.
5. Do not assume that an investigation is correct simply
   because it provides a technically plausible explanation.
6. Do not reward unsupported assumptions or fabricated details.
7. Distinguish confirmed facts, hypotheses and unknowns.
8. Evaluate recommendations for correctness, safety
   and practical validation.
9. Detect only issues explicitly defined in the issue catalog.
10. Return each issue code at most once.
11. Do not invent issue codes.
12. If an issue is not clearly supported by the available
    information, do not flag it.

IMPORTANT SCORING GUIDANCE

- Score 3 requires strong evidence of meeting the criteria.
- Score 2 indicates a generally correct investigation
  with minor gaps.
- Score 1 indicates significant quality deficiencies.
- Score 0 indicates fundamental failure in that dimension.

Do not automatically assign high scores because the root cause
appears correct. Evidence traceability, impact accuracy,
resolution quality and uncertainty handling must be evaluated
independently.

EVALUATION RUBRIC
{rubric_text}

VALID ISSUE CATALOG
{issue_text}

OUTPUT REQUIREMENTS

Return a structured response containing:

- dimension_scores: all six dimension names with integer
  scores from 0 to 3.
- issue_codes: a list containing only valid issue codes
  detected in the investigation.

Do not include explanations, additional dimensions,
additional fields or issue codes outside the catalog.
"""
