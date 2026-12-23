
from types import SimpleNamespace

from investigation.llm.key_manager import AllAPIKeysUnavailableError
from investigation.services import investigation_service



def make_investigation_db():
    """Create a minimal DB mock containing an existing incident."""

    incident = SimpleNamespace(status="investigating")

    db = SimpleNamespace(
        commit=lambda: None,
        rollback=lambda: None,
    )

    def fake_get(model, incident_id):
        if model is investigation_service.Incident:
            assert incident_id == 10
            return incident

        return None

    db.get = fake_get

    return db



def test_primary_model_success_stops_fallback(monkeypatch):
    model_sequence = [
        ("gemini", "gemini-3.8-flash"),
        ("gemini", "gemini-3.5-flash-lite"),
        ("groq", "qwen/qwen3.8-27b"),
        ("groq", "openai/gpt-oss-120b"),
    ]

    monkeypatch.setattr(
        investigation_service,
        "_get_model_sequence",
        lambda: model_sequence,
    )

    monkeypatch.setattr(
        investigation_service,
        "get_investigation_input",
        lambda db, incident_id: {"incident_id": incident_id},
    )

    successful_investigation = SimpleNamespace(
        id=101,
        model_provider="gemini",
        model_name="gemini-3.8-flash",
    )

    attempt_mock = make_investigation_db()
    calls = []

    def fake_attempt(**kwargs):
        calls.append(kwargs)
        return successful_investigation

    monkeypatch.setattr(
        investigation_service,
        "_run_provider_attempt",
        fake_attempt,
    )

    result = investigation_service.run_investigation(
        db=attempt_mock,
        incident_id=10,
    )

    assert result is successful_investigation
    assert len(calls) == 1
    assert calls[0]["provider_name"] == "gemini"
    assert calls[0]["model_name"] == "gemini-3.8-flash"


def test_retryable_primary_failure_uses_next_model(monkeypatch):
    model_sequence = [
        ("gemini", "gemini-3.8-flash"),
        ("gemini", "gemini-3.5-flash-lite"),
        ("groq", "qwen/qwen3.8-27b"),
        ("groq", "openai/gpt-oss-120b"),
    ]

    monkeypatch.setattr(
        investigation_service,
        "_get_model_sequence",
        lambda: model_sequence,
    )

    monkeypatch.setattr(
        investigation_service,
        "get_investigation_input",
        lambda db, incident_id: {"incident_id": incident_id},
    )

    successful_investigation = SimpleNamespace(
        id=102,
        model_provider="gemini",
        model_name="gemini-3.5-flash-lite",
    )

    calls = []

    def fake_attempt(**kwargs):
        calls.append(
            (
                kwargs["provider_name"],
                kwargs["model_name"],
            )
        )

        if len(calls) == 1:
            raise AllAPIKeysUnavailableError(
                "All Gemini API keys are cooling down."
            )

        return successful_investigation

    monkeypatch.setattr(
        investigation_service,
        "_run_provider_attempt",
        fake_attempt,
    )

    result = investigation_service.run_investigation(
        db=make_investigation_db(),
        incident_id=10,
    )

    assert result is successful_investigation
    assert calls == [
        ("gemini", "gemini-3.8-flash"),
        ("gemini", "gemini-3.5-flash-lite"),
    ]


def test_both_gemini_models_fail_then_groq_succeeds(monkeypatch):
    model_sequence = [
        ("gemini", "gemini-3.8-flash"),
        ("gemini", "gemini-3.5-flash-lite"),
        ("groq", "qwen/qwen3.8-27b"),
        ("groq", "openai/gpt-oss-120b"),
    ]

    monkeypatch.setattr(
        investigation_service,
        "_get_model_sequence",
        lambda: model_sequence,
    )

    monkeypatch.setattr(
        investigation_service,
        "get_investigation_input",
        lambda db, incident_id: {"incident_id": incident_id},
    )

    successful_investigation = SimpleNamespace(
        id=103,
        model_provider="groq",
        model_name="qwen/qwen3.8-27b",
    )

    calls = []

    def fake_attempt(**kwargs):
        provider = kwargs["provider_name"]
        model = kwargs["model_name"]
        calls.append((provider, model))

        if provider == "gemini":
            raise AllAPIKeysUnavailableError(
                "Gemini keys unavailable."
            )

        return successful_investigation

    monkeypatch.setattr(
        investigation_service,
        "_run_provider_attempt",
        fake_attempt,
    )

    result = investigation_service.run_investigation(
        db=make_investigation_db(),
        incident_id=10,
    )

    assert result is successful_investigation
    assert calls == model_sequence[:3]


def test_non_retryable_failure_stops_fallback(monkeypatch):
    import pytest

    model_sequence = [
        ("gemini", "gemini-3.8-flash"),
        ("gemini", "gemini-3.5-flash-lite"),
        ("groq", "qwen/qwen3.8-27b"),
        ("groq", "openai/gpt-oss-120b"),
    ]

    monkeypatch.setattr(
        investigation_service,
        "_get_model_sequence",
        lambda: model_sequence,
    )

    monkeypatch.setattr(
        investigation_service,
        "get_investigation_input",
        lambda db, incident_id: {"incident_id": incident_id},
    )

    calls = []

    def fake_attempt(**kwargs):
        calls.append(kwargs["model_name"])
        raise ValueError("Invalid request configuration.")

    monkeypatch.setattr(
        investigation_service,
        "_run_provider_attempt",
        fake_attempt,
    )

    with pytest.raises(
        ValueError,
        match="Invalid request configuration",
    ):
        investigation_service.run_investigation(
            db=make_investigation_db(),
            incident_id=10,
        )

    assert calls == ["gemini-3.8-flash"]


def test_all_models_fail_raises_last_error(monkeypatch):
    import pytest

    model_sequence = [
        ("gemini", "gemini-3.8-flash"),
        ("gemini", "gemini-3.5-flash-lite"),
        ("groq", "qwen/qwen3.8-27b"),
        ("groq", "openai/gpt-oss-120b"),
    ]

    monkeypatch.setattr(
        investigation_service,
        "_get_model_sequence",
        lambda: model_sequence,
    )

    monkeypatch.setattr(
        investigation_service,
        "get_investigation_input",
        lambda db, incident_id: {"incident_id": incident_id},
    )

    calls = []

    def fake_attempt(**kwargs):
        calls.append(kwargs["model_name"])

        raise AllAPIKeysUnavailableError(
            f"{kwargs['model_name']} unavailable."
        )

    monkeypatch.setattr(
        investigation_service,
        "_run_provider_attempt",
        fake_attempt,
    )

    with pytest.raises(
        AllAPIKeysUnavailableError,
        match="openai/gpt-oss-120b unavailable",
    ):
        investigation_service.run_investigation(
            db=make_investigation_db(),
            incident_id=10,
        )

    assert calls == [model for _, model in model_sequence]


class FakeDBSession:
    """Minimal database session mock for investigation persistence tests."""

    def __init__(self):
        self.records = []
        self.next_id = 1
        self.commit_count = 0
        self.rollback_count = 0

    def add(self, record):
        self.records.append(record)

    def commit(self):
        self.commit_count += 1

    def refresh(self, record):
        if record.id is None:
            record.id = self.next_id
            self.next_id += 1

    def rollback(self):
        self.rollback_count += 1

    def get(self, model, record_id):
        return next(
            (
                record
                for record in self.records
                if isinstance(record, model) and record.id == record_id
            ),
            None,
        )


def test_provider_attempt_persists_successful_investigation(monkeypatch):
    db = FakeDBSession()

    expected_result = {
        "findings": [{"fact": "A source table is missing."}],
        "scores": {},
    }

    class FakeResult:
        def model_dump(self, mode):
            assert mode == "json"
            return expected_result

    class FakeProvider:
        model_name = "gemini-3.8-flash"

        def investigate(
            self,
            investigation_input,
            prompt_version,
            additional_context=None,
        ):
            assert investigation_input == {"incident_id": 10}
            assert additional_context == {"notebook_source": "test"}
            return FakeResult()

    monkeypatch.setattr(
        investigation_service,
        "get_llm_provider",
        lambda **kwargs: FakeProvider(),
    )

    result = investigation_service._run_provider_attempt(
        db=db,
        incident_id=10,
        provider_name="gemini",
        model_name="gemini-3.8-flash",
        investigation_input={"incident_id": 10},
        prompt_version="V4",
        additional_context={"notebook_source": "test"},
    )

    assert len(db.records) == 1
    assert result is db.records[0]

    assert result.id == 1
    assert result.incident_id == 10
    assert result.model_provider == "gemini"
    assert result.model_name == "gemini-3.8-flash"
    assert result.investigation_status == "completed"
    assert result.prompt_version == "V4"
    assert result.result == expected_result
    assert result.error_message is None
    assert result.started_at is not None
    assert result.completed_at is not None

    assert db.commit_count == 2
    assert db.rollback_count == 0


def test_provider_attempt_persists_failed_investigation(monkeypatch):
    import pytest

    db = FakeDBSession()

    class FakeProvider:
        model_name = "gemini-3.8-flash"

        def investigate(
            self,
            investigation_input,
            prompt_version,
            additional_context=None,
        ):
            raise TimeoutError("Gemini request timed out.")

    monkeypatch.setattr(
        investigation_service,
        "get_llm_provider",
        lambda **kwargs: FakeProvider(),
    )

    with pytest.raises(
        TimeoutError,
        match="Gemini request timed out",
    ):
        investigation_service._run_provider_attempt(
            db=db,
            incident_id=10,
            provider_name="gemini",
            model_name="gemini-3.8-flash",
            investigation_input={"incident_id": 10},
            prompt_version="V4",
        )

    assert len(db.records) == 1

    failed_record = db.records[0]

    assert failed_record.id == 1
    assert failed_record.incident_id == 10
    assert failed_record.model_provider == "gemini"
    assert failed_record.model_name == "gemini-3.8-flash"
    assert failed_record.investigation_status == "failed"
    assert failed_record.prompt_version == "V4"
    assert failed_record.result is None
    assert failed_record.error_message == (
        "TimeoutError: Gemini request timed out."
    )
    assert failed_record.started_at is not None
    assert failed_record.completed_at is not None

    assert db.commit_count == 2
    assert db.rollback_count == 1
