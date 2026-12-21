
from copy import deepcopy
from typing import Any


def prepare_evidence_for_llm(evidence_payload: dict[str, Any],) -> dict[str, Any]:
    """
    Prepare Evidence V1 for LLM input.

    Retains all extracted evidence except:
    - Complete raw log
    - Complete Python traceback
    - Complete JVM stacktrace

    The original stored evidence remains unchanged.
    """

    payload = deepcopy(evidence_payload)

    payload.get("metadata", {}).pop("raw_log", None)

    payload.get("python_context", {}).pop(
        "python_traceback", None
    )

    payload.get("jvm_context", {}).pop(
        "jvm_stacktrace", None
    )

    return payload
