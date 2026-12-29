from settings import get_settings


def test_model_path_comes_from_env(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", "other.joblib")
    settings = get_settings()

    assert settings.model_path == "other.joblib"


def test_log_level_comes_from_env(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "ERROR")
    settings = get_settings()

    assert settings.log_level == "ERROR"


def test_api_url_comes_from_env(monkeypatch):
    monkeypatch.setenv("API_URL", "http://example.com")
    settings = get_settings()

    assert settings.api_url == "http://example.com"
