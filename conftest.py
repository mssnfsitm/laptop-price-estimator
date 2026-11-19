from pathlib import Path
import pytest

@pytest.fixture
def project_dir() -> Path:
    """Function exists to automate project_dir.

    Returns:
        File path.
    """
    return Path(__file__).resolve().parent
 