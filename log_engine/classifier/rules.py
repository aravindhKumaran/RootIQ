
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class ClassificationRule:
    """
    Defines a deterministic failure classification rule.
    """

    rule_id: str
    match_field: str
    match_value: str
    match_type: Literal["exact", "prefix"]
    failure_category: str
    failure_type: str


CLASSIFICATION_RULES = (

    ClassificationRule(
        rule_id="python_key_error",
        match_field="python_exception_type",
        match_value="KeyError",
        match_type="exact",
        failure_category="PYTHON_RUNTIME",
        failure_type="KEY_ERROR",
    ),

    ClassificationRule(
        rule_id="spark_missing_table",
        match_field="spark_error_class",
        match_value="TABLE_OR_VIEW_NOT_FOUND",
        match_type="exact",
        failure_category="METADATA_RESOLUTION",
        failure_type="TABLE_NOT_FOUND",
    ),

    ClassificationRule(
        rule_id="spark_cast_invalid_input",
        match_field="spark_error_class",
        match_value="CAST_INVALID_INPUT",
        match_type="exact",
        failure_category="DATA_TYPE_CONVERSION",
        failure_type="CAST_INVALID_INPUT",
    ),

    ClassificationRule(
        rule_id="spark_unresolved_column",
        match_field="spark_error_class",
        match_value="UNRESOLVED_COLUMN",
        match_type="prefix",
        failure_category="SCHEMA_RESOLUTION",
        failure_type="UNRESOLVED_COLUMN",
    ),

    ClassificationRule(
        rule_id="spark_config_not_available",
        match_field="spark_error_class",
        match_value="CONFIG_NOT_AVAILABLE",
        match_type="prefix",
        failure_category="CONFIGURATION_ERROR",
        failure_type="CONFIG_NOT_AVAILABLE",
    ),

)
