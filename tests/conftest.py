from pathlib import Path

import pytest


@pytest.fixture
def log_fixture_dir():
    return Path(__file__).parent / "fixtures" / "logs"