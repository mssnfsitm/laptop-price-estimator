import pandas as pd
import pytest
from fastapi.testclient import TestClient

from api import app, get_pricer
from settings import Settings, get_settings
from validation import LaptopValidationError


@pytest.fixture
def laptop():
    return {
        "age_years": 2,
        "ram_gb": 16,
        "storage_gb": 512,
        "brand": "Dell",
        "condition": "good",
    }


@pytest.fixture
def auth_headers(monkeypatch):
    monkeypatch.setenv("API_KEY", "test-key")
    return {"X-API-Key": "test-key"}


def test_predict_returns_price(client, laptop):

    response = client.post("/predict", json=laptop)

    assert response.status_code == 200
    assert response.json()["price_pln"] > 0


@pytest.mark.parametrize(
    "field, value",
    [
        ("brand", "Apple"),
        ("age_years", 176),
        ("ram_gb", 1),
        ("condition", "siema"),
    ],
)
def test_predict_rejects_bad_data(client, laptop, field, value):
    laptop[field] = value

    response = client.post("/predict", json=laptop)

    assert response.status_code == 422


class FakePricer:
    def price(self, table):
        return pd.DataFrame({"predicted_price_pln": [1000.0]})


def get_fake_pricer():
    return FakePricer()


def test_predict_returns_fake_price(client, laptop):
    app.dependency_overrides[get_pricer] = get_fake_pricer

    response = client.post("/predict", json=laptop)
    app.dependency_overrides.clear()

    assert response.json()["price_pln"] == 1000.0


class BrokenPricer:
    def price(self, table):
        raise LaptopValidationError("RAM must be greater than zero.")


def get_broken_pricer():
    return BrokenPricer()


def test_predict_returns_400_for_invalid_laptop(client, laptop):
    app.dependency_overrides[get_pricer] = get_broken_pricer

    response = client.post("/predict", json=laptop)
    app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json()["error"] == "invalid_laptop"
    assert response.json()["detail"] == "RAM must be greater than zero."


class CrashingPricer:
    def price(self, table):
        raise RuntimeError("secret path C:/models/laptop_model.joblib")


def get_crashing_pricer():
    return CrashingPricer()


def test_predict_hides_unexpected_errors(laptop):
    app.dependency_overrides[get_pricer] = get_crashing_pricer

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post("/predict", json=laptop)
    app.dependency_overrides.clear()

    assert response.status_code == 500
    assert "secret" not in response.text
    assert "X-Request-ID" in response.headers


def test_brand_supported(client):
    response = client.get("/brands/Dell")

    assert response.status_code == 200
    assert response.json()["supported"] is True


def test_brand_not_supported(client):
    response = client.get("/brands/Apple")

    assert response.status_code == 404
    assert response.json()["error"] == "http_error"


def test_response_has_request_id(client):
    response = client.get("/brands/Dell")

    assert "X-Request-ID" in response.headers


def test_predict_batch_returns_prices(client, laptop, auth_headers):
    response = client.post(
        "/v1/predict/batch", json=[laptop, laptop], headers=auth_headers
    )

    assert response.status_code == 200
    assert len(response.json()["prices"]) == 2


def test_predict_batch_rejects_empty_list(client, auth_headers):
    response = client.post("/v1/predict/batch", json=[], headers=auth_headers)

    assert response.status_code == 422


def test_predict_batch_rejects_bad_price_range(client, laptop, auth_headers):
    response = client.post(
        "/v1/predict/batch",
        params={"min_price": 3000, "max_price": 1000},
        json=[laptop],
        headers=auth_headers,
    )

    assert response.status_code == 400


def test_predict_batch_rejects_wrong_key(client, laptop, auth_headers):
    response = client.post(
        "/v1/predict/batch", json=[laptop], headers={"X-API-Key": "wrong"}
    )

    assert response.status_code == 401


def test_predict_batch_closed_without_server_key(client, laptop, monkeypatch):
    monkeypatch.setitem(
        app.dependency_overrides, get_settings, lambda: Settings(api_key=None)
    )

    response = client.post("/v1/predict/batch", json=[laptop])

    assert response.status_code == 401
