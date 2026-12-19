
from dataclasses import dataclass

from log_engine.classifier.rules import (
    CLASSIFICATION_RULES,
    ClassificationRule,
)


@dataclass(frozen=True)
class ClassificationResult:
    classification_status: str
    failure_category: str | None
    failure_type: str | None
    classification_rule: str | None
    classifier_version: str


CLASSIFIER_VERSION = "1.0"


def get_evidence_value(
    evidence: dict,
    field_name: str,
) -> str | None:
    """
    Retrieve a classification field from Evidence V1.
    """

    field_locations = {
        "python_exception_type": (
            "exception",
            "python_exception_type",
        ),
        "spark_error_class": (
            "exception",
            "spark_error_class",
        ),
    }

    location = field_locations.get(field_name)

    if location is None:
        return None

    section, key = location

    value = evidence.get(section, {}).get(key)

    if isinstance(value, str) and value.strip():
        return value.strip()

    return None



def matches_rule(
    value: str | None,
    rule: ClassificationRule,
) -> bool:
    """
    Check whether an extracted evidence value matches a rule.
    """

    if value is None:
        return False

    if rule.match_type == "exact":
        return value == rule.match_value

    if rule.match_type == "prefix":
        return (
            value == rule.match_value
            or value.startswith(f"{rule.match_value}.")
        )

    return False


def classify_evidence(
    evidence: dict,
) -> ClassificationResult:
    """
    Classify Evidence V1 using deterministic rules.
    """

    for rule in CLASSIFICATION_RULES:

        evidence_value = get_evidence_value(
            evidence=evidence,
            field_name=rule.match_field,
        )

        if matches_rule(evidence_value, rule):
            return ClassificationResult(
                classification_status="classified",
                failure_category=rule.failure_category,
                failure_type=rule.failure_type,
                classification_rule=rule.rule_id,
                classifier_version=CLASSIFIER_VERSION,
            )

    return ClassificationResult(
        classification_status="unknown",
        failure_category=None,
        failure_type=None,
        classification_rule=None,
        classifier_version=CLASSIFIER_VERSION,
    )
