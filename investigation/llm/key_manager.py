
from threading import Lock
from time import monotonic

from backend.app.core.config import settings

DEFAULT_COOLDOWN_SECONDS = 60
RATE_LIMIT_COOLDOWN_SECONDS = 60
QUOTA_EXHAUSTED_COOLDOWN_SECONDS = 86400
SERVICE_UNAVAILABLE_COOLDOWN_SECONDS = 60


class AllAPIKeysUnavailableError(RuntimeError):
    """Raised when all configured API keys are unavailable."""


class APIKeyManager:

    def __init__(
        self,
        provider: str,
        api_keys: list[str],
        cooldown_seconds: int = DEFAULT_COOLDOWN_SECONDS,
    ):
        self.provider = provider
        self._api_keys = [key.strip() for key in api_keys if key.strip()]
        self._cooldown_seconds = cooldown_seconds
        self._cooldowns: dict[int, float] = {}
        self._current_index = 0
        self._lock = Lock()

    @property
    def key_count(self) -> int:
        return len(self._api_keys)

    def get_next_key(self) -> str:

        with self._lock:

            if not self._api_keys:
                raise AllAPIKeysUnavailableError(
                    f"No API keys configured for provider: {self.provider}"
                )

            current_time = monotonic()

            for _ in range(len(self._api_keys)):
                index = self._current_index

                self._current_index = (
                    self._current_index + 1
                ) % len(self._api_keys)

                cooldown_until = self._cooldowns.get(index, 0)

                if current_time >= cooldown_until:
                    self._cooldowns.pop(index, None)
                    return self._api_keys[index]

            raise AllAPIKeysUnavailableError(
                f"All API keys for {self.provider} are currently cooling down."
            )

    def mark_key_unavailable(
        self,
        key: str,
        cooldown_seconds: int | None = None,
    ):
        with self._lock:

            try:
                index = self._api_keys.index(key)
            except ValueError:
                raise ValueError("Unknown API key.")

            cooldown = (
                cooldown_seconds
                if cooldown_seconds is not None
                else self._cooldown_seconds
            )

            if cooldown < 0:
                raise ValueError("Cooldown cannot be negative.")

            self._cooldowns[index] = monotonic() + cooldown


gemini_key_manager = APIKeyManager(
    provider="gemini",
    api_keys=settings.get_provider_api_keys("gemini"),
)

groq_key_manager = APIKeyManager(
    provider="groq",
    api_keys=settings.get_provider_api_keys("groq"),
)


def get_key_manager(provider: str) -> APIKeyManager:

    provider = provider.strip().lower()

    managers = {
        "gemini": gemini_key_manager,
        "groq": groq_key_manager,
    }

    manager = managers.get(provider)

    if manager is None:
        raise ValueError(f"Unsupported provider: {provider}")

    return manager
