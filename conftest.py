from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import app


@pytest.fixture
def project_dir() -> Path:
    """This allows the tests to locate project files regardless of where you run pytest from..

    Returns:
        Path to the project folder (the folder containing conftest.py).
    """
    return Path(__file__).resolve().parent


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
