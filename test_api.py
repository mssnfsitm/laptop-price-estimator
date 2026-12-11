import pandas as pd
import pytest

from api import app, get_pricer


@pytest.fixture
def laptop():
    return {
        "age_years": 2,
        "ram_gb": 16,
        "storage_gb": 512,
        "brand": "Dell",
        "condition": "good",
    }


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
