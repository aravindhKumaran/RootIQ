
import pytest

from log_engine.classifier.classifier import classify_evidence


@pytest.mark.parametrize(
    "exception, expected_category, expected_type, expected_rule",
    [
        (
            {
                "python_exception_type": "KeyError",
                "spark_error_class": None,
            },
            "PYTHON_RUNTIME",
            "KEY_ERROR",
            "python_key_error",
        ),
        (
            {
                "python_exception_type": "AnalysisException",
                "spark_error_class": "TABLE_OR_VIEW_NOT_FOUND",
            },
            "METADATA_RESOLUTION",
            "TABLE_NOT_FOUND",
            "spark_missing_table",
        ),
        (
            {
                "python_exception_type": "NumberFormatException",
                "spark_error_class": "CAST_INVALID_INPUT",
            },
            "DATA_TYPE_CONVERSION",
            "CAST_INVALID_INPUT",
            "spark_cast_invalid_input",
        ),
        (
            {
                "python_exception_type": "AnalysisException",
                "spark_error_class": "UNRESOLVED_COLUMN.WITH_SUGGESTION",
            },
            "SCHEMA_RESOLUTION",
            "UNRESOLVED_COLUMN",
            "spark_unresolved_column",
        ),
        (
            {
                "python_exception_type": "AnalysisException",
                "spark_error_class": "CONFIG_NOT_AVAILABLE.WITHOUT_SUGGESTION",
            },
            "CONFIGURATION_ERROR",
            "CONFIG_NOT_AVAILABLE",
            "spark_config_not_available",
        ),
    ],
)
def test_classify_known_failures(
    exception,
    expected_category,
    expected_type,
    expected_rule,
):
    evidence = {
        "exception": exception,
    }

    result = classify_evidence(evidence)

    assert result.classification_status == "classified"
    assert result.failure_category == expected_category
    assert result.failure_type == expected_type
    assert result.classification_rule == expected_rule
    assert result.classifier_version == "1.0"


def test_unknown_failure():
    evidence = {
        "exception": {
            "python_exception_type": "SomeUnknownException",
            "spark_error_class": "UNKNOWN_ERROR",
        }
    }

    result = classify_evidence(evidence)

    assert result.classification_status == "unknown"
    assert result.failure_category is None
    assert result.failure_type is None
    assert result.classification_rule is None



def test_prefix_rule_does_not_match_unrelated_error_class():
    evidence = {
        "exception": {
            "python_exception_type": "AnalysisException",
            "spark_error_class": "UNRESOLVED_COLUMNISH",
        }
    }

    result = classify_evidence(evidence)

    assert result.classification_status == "unknown"
    assert result.failure_category is None
    assert result.failure_type is None
    assert result.classification_rule is None
