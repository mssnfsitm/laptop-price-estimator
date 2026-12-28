from settings import get_settings


def test_model_path_comes_from_env(monkeypatch):
    monkeypatch.setenv("MODEL_PATH", "other.joblib")
    settings = get_settings()

    assert settings.model_path == "other.joblib"
