from pathlib import Path

import pytest


@pytest.fixture
def project_dir() -> Path:
    """This allows the tests to locate project files regardless of where you run pytest from..

    Returns:
        Path to the project folder (the folder containing conftest.py).
    """
    return Path(__file__).resolve().parent
