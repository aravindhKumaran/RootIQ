
from investigation.prompts.investigation_v1 import (
    INVESTIGATION_SYSTEM_PROMPT as V1_PROMPT,
)

from investigation.prompts.investigation_v2 import (
    INVESTIGATION_SYSTEM_PROMPT as V2_PROMPT,
)


ACTIVE_PROMPT_VERSION = "v2"

PROMPT_REGISTRY = {
    "v1": V1_PROMPT,
    "v2": V2_PROMPT,
}


def get_investigation_prompt(version: str = ACTIVE_PROMPT_VERSION) -> str:
    try:
        return PROMPT_REGISTRY[version]
    except KeyError:
        raise ValueError(
            f"Unsupported investigation prompt version: {version}"
        )
