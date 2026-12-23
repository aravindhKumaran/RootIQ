
from investigation.prompts.investigation_v1 import (
    INVESTIGATION_SYSTEM_PROMPT as V1_PROMPT,
)

from investigation.prompts.investigation_v2 import (
    INVESTIGATION_SYSTEM_PROMPT as V2_PROMPT,
)

from investigation.prompts.investigation_v3 import INVESTIGATION_SYSTEM_PROMPT as V3_PROMPT
from investigation.prompts.investigation_v4 import INVESTIGATION_SYSTEM_PROMPT as V4_PROMPT
from investigation.prompts.investigation_v5 import INVESTIGATION_SYSTEM_PROMPT as V5_PROMPT


ACTIVE_PROMPT_VERSION = "v5"

PROMPT_REGISTRY = {
    "v1": V1_PROMPT,
    "v2": V2_PROMPT,
    "v3": V3_PROMPT,
    "v4": V4_PROMPT,
    "v5": V5_PROMPT,
}


def get_investigation_prompt(version: str = ACTIVE_PROMPT_VERSION) -> str:
    try:
        return PROMPT_REGISTRY[version]
    except KeyError:
        raise ValueError(
            f"Unsupported investigation prompt version: {version}"
        )
